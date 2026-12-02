"""Model backends. Each has one method: complete(system, messages) -> Reply.

- OpenAIBackend: any OpenAI-compatible /chat/completions endpoint, over urllib.
- OmpBackend: the omp command-line tool in non-interactive JSON mode.
- FakeBackend: canned and rule-based answers, no network. For tests and dry runs.
"""
import atexit
import json
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from urllib.parse import urlparse

from .config import RoleConfig
from .contract import sha


@dataclass
class Reply:
    text: str
    tokens_in: int | None
    tokens_out: int | None
    cost_usd: float | None      # as reported by the backend, if it reports one
    provider: str
    region: str
    seconds: float
    raw_model: str


class BackendError(Exception):
    """The call failed: no usable answer."""


class Refused(BackendError):
    """The model or the provider refused to answer."""


class OpenAIBackend:
    """POST <base_url>/chat/completions with a bearer key and temperature 0."""

    def __init__(self, cfg: RoleConfig, timeout_s: float):
        if not cfg.base_url:
            raise BackendError(f"ELFMO_{cfg.name}_BASE_URL is not set")
        self.url = cfg.base_url.rstrip("/") + "/chat/completions"
        self.key = cfg.api_key
        self.model = cfg.require_model()
        self.timeout_s = timeout_s
        self.provider = urlparse(cfg.base_url).hostname or "unknown"
        self.thinking = cfg.thinking
        self.openrouter = self.provider.endswith("openrouter.ai")

    def body(self, system: str, messages: list) -> dict:
        body = {"model": self.model, "temperature": 0,
                "messages": [{"role": "system", "content": system}] + messages}
        if self.openrouter:
            # OpenRouter: report the cost in `usage`, and apply the role's thinking setting to reasoning
            # models ("off" turns reasoning off; otherwise it is the effort, for example "low").
            body["usage"] = {"include": True}
            body["reasoning"] = {"enabled": False} if self.thinking == "off" else {"effort": self.thinking}
        return body

    def complete(self, system: str, messages: list) -> Reply:
        body = self.body(system, messages)
        headers = {"Content-Type": "application/json"}
        if self.key:
            headers["Authorization"] = "Bearer " + self.key
        req = urllib.request.Request(self.url, data=json.dumps(body).encode("utf-8"), headers=headers)
        t0 = time.monotonic()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raise BackendError(f"HTTP {e.code} from {self.provider}")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            raise BackendError(f"call to {self.provider} failed: {type(e).__name__}")
        choice = (data.get("choices") or [{}])[0]
        if choice.get("finish_reason") == "content_filter":
            raise Refused("the provider's content filter stopped the answer")
        text = (choice.get("message") or {}).get("content") or ""
        if not text.strip():
            raise BackendError("empty answer")
        usage = data.get("usage") or {}
        # A router names the provider that served the call (OpenRouter: "provider"); keep both.
        provider = f"{self.provider}/{data['provider']}" if isinstance(data.get("provider"), str) else self.provider
        return Reply(text=text, tokens_in=usage.get("prompt_tokens"), tokens_out=usage.get("completion_tokens"),
                     cost_usd=usage.get("cost"), provider=provider, region="unknown",
                     seconds=round(time.monotonic() - t0, 2), raw_model=data.get("model") or self.model)


_NEUTRAL_DIR = None


def neutral_dir() -> str:
    """A fresh empty directory with a harmless name, for omp's working directory.

    omp adds the date and its working directory to the system prompt. A path
    under a home directory would carry a user name to the model, so we use /tmp.
    """
    global _NEUTRAL_DIR
    if _NEUTRAL_DIR is None:
        try:
            _NEUTRAL_DIR = tempfile.mkdtemp(prefix="splitscore-", dir="/tmp")
        except OSError:
            _NEUTRAL_DIR = tempfile.mkdtemp(prefix="splitscore-")
        atexit.register(shutil.rmtree, _NEUTRAL_DIR, True)
    return _NEUTRAL_DIR


def flatten(messages: list) -> str:
    """One prompt text from a conversation, for single-turn backends."""
    if len(messages) == 1:
        return messages[0]["content"]
    parts = ["Earlier turns of this conversation, oldest first:"]
    for m in messages[:-1]:
        parts.append(f"[{m['role']}]\n{m['content']}")
    parts.append(f"Current message:\n[{messages[-1]['role']}]\n{messages[-1]['content']}")
    return "\n\n".join(parts)


OMP_HARNESS_NOTE = ("the omp backend adds its own short harness text (date, working directory, fixed "
                    "instructions) to the system prompt; the outbound log does not show it")


class OmpBackend:
    """Runs `omp -p ... --mode json` with the prompt on standard input."""

    def __init__(self, cfg: RoleConfig, timeout_s: float):
        self.model = cfg.require_model()
        self.thinking = cfg.thinking
        self.timeout_s = timeout_s

    def command(self, system: str) -> list:
        return ["omp", "-p", "--model", self.model, "--no-session", "--no-tools", "--no-skills",
                "--no-rules", "--no-context-files", "--no-extensions", "--no-lsp", "--no-title",
                "--thinking", self.thinking, "--mode", "json", "--cwd", neutral_dir(),
                "--system-prompt", system]

    def complete(self, system: str, messages: list) -> Reply:
        t0 = time.monotonic()
        try:
            proc = subprocess.run(self.command(system), input=flatten(messages), capture_output=True,
                                  text=True, timeout=self.timeout_s)
        except subprocess.TimeoutExpired:
            raise BackendError(f"omp timed out after {self.timeout_s:.0f} s")
        except FileNotFoundError:
            raise BackendError("the omp command was not found")
        try:
            reply = parse_omp(proc.stdout)
        except BackendError as e:
            raise BackendError(f"{e} (omp exit code {proc.returncode})") from None
        reply.seconds = round(time.monotonic() - t0, 2)
        return reply


def parse_omp(stdout: str) -> Reply:
    """Read the turn_end event of omp's JSON-lines output."""
    end = None
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict) and event.get("type") == "turn_end":
            end = event
    if end is None:
        raise BackendError("omp gave no turn_end event")
    msg = end.get("message") or {}
    stop = msg.get("stopReason")
    if stop in ("error", "aborted") or msg.get("errorMessage") or end.get("errorMessage"):
        raise BackendError(f"omp stopped with {stop or 'an error'}")
    if stop == "refusal":
        raise Refused("the model refused")
    text = "".join(p.get("text", "") for p in msg.get("content") or [] if p.get("type") == "text")
    if not text.strip():
        raise BackendError("omp gave an empty answer")
    usage = msg.get("usage") or {}
    # omp reports cached prompt tokens apart from "input"; all of them were sent.
    tokens_in = sum(usage.get(k) or 0 for k in ("input", "cacheRead", "cacheWrite")) if usage else None
    return Reply(text=text, tokens_in=tokens_in, tokens_out=usage.get("output"),
                 cost_usd=(usage.get("cost") or {}).get("total"), provider=msg.get("provider") or "unknown",
                 region="unknown", seconds=0.0, raw_model=msg.get("model") or "unknown")


class FakeBackend:
    """Answers with no network: first a canned reply, else a rule.

    canned: list of {"role", "contains" or "sha256", "reply"}. "contains" is
    looked for in the system prompt and the messages; "sha256" is the hash of
    the prompt text. rule(role, system, prompt) returns the default answer.
    """

    def __init__(self, cfg: RoleConfig, canned: list | None = None, rule=None):
        self.role = cfg.name
        self.model = cfg.require_model()
        self.canned = canned or []
        self.rule = rule

    def complete(self, system: str, messages: list) -> Reply:
        prompt = flatten(messages)
        text = None
        for c in self.canned:
            if c.get("role", self.role) != self.role:
                continue
            if ("contains" in c and (c["contains"] in prompt or c["contains"] in system)) \
                    or c.get("sha256") == sha(prompt):
                text = c["reply"]
                break
        if text is None:
            text = self.rule(self.role, system, prompt) if self.rule else "{}"
        return Reply(text=text, tokens_in=(len(system) + len(prompt)) // 4, tokens_out=len(text) // 4,
                     cost_usd=None, provider="fake", region="unknown", seconds=0.0, raw_model=self.model)


def make_backend(cfg: RoleConfig, timeout_s: float, fake_rule=None, canned=None):
    if cfg.backend == "omp":
        return OmpBackend(cfg, timeout_s)
    if cfg.backend == "fake":
        return FakeBackend(cfg, canned, fake_rule)
    if cfg.backend == "classifier":
        from .classifier import ClassifierBackend
        return ClassifierBackend(cfg, timeout_s)
    return OpenAIBackend(cfg, timeout_s)

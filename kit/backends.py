"""Model backends. Each has one method: complete(system, messages) -> Reply.

- OpenAIBackend: any OpenAI-compatible /chat/completions endpoint, over urllib.
- OmpBackend: the omp command-line tool in non-interactive JSON mode.
- CodexBackend: the Codex command-line tool (`codex exec --json`), for example with a ChatGPT sign-in.
- FakeBackend: canned and rule-based answers, no network. For tests and dry runs.
"""
import atexit
import json
import os
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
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


# Codex: the features and prompt parts turned off for a plain one-turn answer. Tools are off, and Codex's
# skills list, sandbox text and environment context (working folder, date, time zone) are left out.
CODEX_DISABLE = ("apps", "multi_agent", "shell_tool", "view_image", "browser_use", "browser_use_external",
                 "computer_use", "image_generation", "plugins", "goals", "hooks", "skill_search", "sleep_tool",
                 "tool_suggest", "unified_exec", "code_mode_host", "mentions_v2", "realtime_conversation",
                 "workspace_dependencies", "worktrees", "steer", "guardian_approval", "in_app_browser",
                 "in_app_local_automation", "remote_plugin", "skill_mcp_dependency_install",
                 "tool_search_always_defer_mcp_tools", "incremental_tools")
CODEX_CONFIG = ("web_search=disabled", "skills.include_instructions=false", "include_permissions_instructions=false",
                "include_environment_context=false", "skills.bundled.enabled=false")
CODEX_TOOL_ITEMS = ("command_execution", "file_change", "mcp_tool_call", "web_search", "collab_tool_call")
CODEX_HARNESS_NOTE = ("the codex backend runs the Codex command-line tool with a ChatGPT sign-in; the role's system "
                      "prompt replaces Codex's base instructions, but Codex still adds a short note of its own and its "
                      "tool definitions (about 4,000 tokens per call), which the outbound log does not show")


def codex_program() -> list:
    """The Codex command to run. On Windows the npm shim (codex.cmd) would pass every argument through
    cmd.exe, so the native codex.exe inside the npm package is used instead when it can be found."""
    found = shutil.which("codex")
    if not found:
        raise BackendError("the codex command was not found (npm install -g @openai/codex, then codex login)")
    if found.lower().endswith((".cmd", ".bat", ".ps1")):
        pkg = Path(found).parent / "node_modules" / "@openai" / "codex"
        native = sorted(pkg.glob("node_modules/@openai/codex-win32-*/vendor/*/bin/codex.exe")) \
            + sorted(pkg.glob("vendor/*/codex/codex.exe"))
        if native:
            return [str(native[0])]
    return [found]


class CodexBackend:
    """Runs `codex exec --json` with the prompt on standard input. The system prompt is written to a file
    that replaces Codex's base instructions. Tools are off and the working folder is empty."""

    def __init__(self, cfg: RoleConfig, timeout_s: float):
        self.model = cfg.require_model()
        # Codex models have no "off": their lowest reasoning effort is "low".
        self.effort = "low" if cfg.thinking == "off" else cfg.thinking
        self.timeout_s = timeout_s
        self.program = None
        # Optional Codex service tier, e.g. "priority" (Codex's "Fast" mode: same model, served faster, more
        # usage). Unset leaves the model's default tier. It changes latency only, so record it in the run facts.
        self.service_tier = os.environ.get("ELFMO_CODEX_SERVICE_TIER") or None

    def command(self, instructions: str) -> list:
        cmd = (self.program or ["codex"]) + [
            "exec", "--json", "--ephemeral", "--skip-git-repo-check", "--ignore-user-config", "--ignore-rules",
            "--sandbox", "read-only", "--cd", neutral_dir(), "--model", self.model,
            "-c", f"model_instructions_file={instructions}", "-c", f"model_reasoning_effort={self.effort}"]
        if self.service_tier:
            cmd += ["-c", f"service_tier={self.service_tier}"]
        for kv in CODEX_CONFIG:
            cmd += ["-c", kv]
        for feature in CODEX_DISABLE:
            cmd += ["--disable", feature]
        return cmd + ["-"]

    def complete(self, system: str, messages: list) -> Reply:
        if self.program is None:
            self.program = codex_program()
        fd, path = tempfile.mkstemp(prefix="instructions-", suffix=".md")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(system)
        t0 = time.monotonic()
        try:
            proc = subprocess.run(self.command(Path(path).as_posix()), input=flatten(messages), capture_output=True,
                                  text=True, encoding="utf-8", errors="replace", timeout=self.timeout_s)
        except subprocess.TimeoutExpired:
            raise BackendError(f"codex timed out after {self.timeout_s:.0f} s")
        except FileNotFoundError:
            raise BackendError("the codex command was not found")
        finally:
            os.remove(path)
        try:
            reply = parse_codex(proc.stdout, self.model)
        except BackendError as e:
            raise BackendError(f"{e} (codex exit code {proc.returncode})") from None
        reply.seconds = round(time.monotonic() - t0, 2)
        return reply


def parse_codex(stdout: str, model: str) -> Reply:
    """Read the JSON-lines events of `codex exec --json`: the last agent message and the turn's usage.
    An `error` item before the turn is a notice, not a failure; a used tool fails the call, because the
    outbound log could not show what the tool sent."""
    text, usage, failure, tool = None, None, None, None
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        kind = event.get("type")
        item = event.get("item") if isinstance(event.get("item"), dict) else {}
        if kind == "item.completed" and item.get("type") == "agent_message":
            text = item.get("text") or ""
        elif kind in ("item.started", "item.completed") and item.get("type") in CODEX_TOOL_ITEMS:
            tool = item.get("type")
        elif kind == "turn.completed":
            usage = event.get("usage") or {}
        elif kind == "turn.failed":
            failure = (event.get("error") or {}).get("message") or "the turn failed"
        elif kind == "error":
            failure = event.get("message") or "error"
    if tool:
        raise BackendError(f"codex used a tool ({tool})")
    if failure and not (text or "").strip():
        raise BackendError(f"codex: {str(failure)[:200]}")
    if usage is None:
        raise BackendError("codex gave no turn.completed event")
    if not (text or "").strip():
        raise BackendError("codex gave an empty answer")
    return Reply(text=text, tokens_in=usage.get("input_tokens"), tokens_out=usage.get("output_tokens"),
                 cost_usd=None, provider="chatgpt.com/codex", region="unknown", seconds=0.0, raw_model=model)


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
    if cfg.backend == "codex":
        return CodexBackend(cfg, timeout_s)
    if cfg.backend == "fake":
        return FakeBackend(cfg, canned, fake_rule)
    return OpenAIBackend(cfg, timeout_s)

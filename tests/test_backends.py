"""Backends and settings, with no network (the HTTP test uses a server on 127.0.0.1)."""
import json
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

from kit.backends import BackendError, CodexBackend, OmpBackend, OpenAIBackend, flatten, parse_codex, parse_omp
from kit.config import RoleConfig, load_dotenv, load_settings


def role(**kw):
    base = dict(name="CLOUD_TOP", backend="openai", model="m-1", base_url=None, api_key=None, price_in=None,
                price_out=None, thinking="off", standin=False)
    base.update(kw)
    return RoleConfig(**base)


def omp_output(content, stop="stop", usage=None):
    end = {"type": "turn_end", "message": {"role": "assistant", "content": content, "provider": "mistral",
                                           "model": "small-1", "stopReason": stop,
                                           "usage": usage or {"input": 12, "output": 3, "cost": {"total": 0.0001}}}}
    return "\n".join([json.dumps({"type": "agent_start"}), "not json", json.dumps(end), json.dumps({"type": "agent_end"})])


class OmpTest(unittest.TestCase):
    def test_parse_turn_end(self):
        r = parse_omp(omp_output([{"type": "thinking", "thinking": "hmm"}, {"type": "text", "text": "pong"}]))
        self.assertEqual((r.text, r.tokens_in, r.tokens_out, r.cost_usd, r.provider, r.raw_model),
                         ("pong", 12, 3, 0.0001, "mistral", "small-1"))

    def test_failures(self):
        with self.assertRaises(BackendError):
            parse_omp(json.dumps({"type": "agent_end"}))
        with self.assertRaises(BackendError):
            parse_omp(omp_output([{"type": "text", "text": "x"}], stop="error"))
        with self.assertRaises(BackendError):
            parse_omp(omp_output([{"type": "text", "text": "  "}]))

    def test_command_uses_neutral_dir_and_no_file_argument(self):
        cmd = OmpBackend(role(backend="omp", model="mistral/ministral-8b-latest"), 10).command("SYS")
        cwd = cmd[cmd.index("--cwd") + 1]
        self.assertIn("splitscore-", cwd)
        self.assertNotIn(str(Path.home()), cwd)
        self.assertFalse(any(c.startswith("@") for c in cmd))
        self.assertEqual(cmd[-2:], ["--system-prompt", "SYS"])

    def test_flatten(self):
        self.assertEqual(flatten([{"role": "user", "content": "hi"}]), "hi")
        text = flatten([{"role": "user", "content": "a"}, {"role": "assistant", "content": "b"},
                        {"role": "user", "content": "c"}])
        self.assertTrue(text.index("[user]\na") < text.index("[assistant]\nb") < text.index("Current message"))


def codex_output(*items, usage=None, extra=()):
    lines = [json.dumps({"type": "thread.started", "thread_id": "t-1"}),
             json.dumps({"type": "item.completed", "item": {"id": "item_0", "type": "error",
                                                            "message": "Code Mode is unavailable"}}),
             json.dumps({"type": "turn.started"})]
    lines += [json.dumps({"type": "item.completed", "item": item}) for item in items]
    lines += [json.dumps(e) for e in extra]
    if usage is not False:
        lines.append(json.dumps({"type": "turn.completed", "usage": usage or {
            "input_tokens": 4400, "cached_input_tokens": 0, "output_tokens": 9, "reasoning_output_tokens": 0}}))
    return "\n".join(lines)


class CodexTest(unittest.TestCase):
    def test_parse_last_message_and_usage(self):
        r = parse_codex(codex_output({"id": "item_1", "type": "reasoning", "text": "hmm"},
                                     {"id": "item_2", "type": "agent_message", "text": '{"answer": 391}'}), "m-1")
        self.assertEqual((r.text, r.tokens_in, r.tokens_out, r.cost_usd, r.provider, r.raw_model),
                         ('{"answer": 391}', 4400, 9, None, "chatgpt.com/codex", "m-1"))

    def test_failures(self):
        with self.assertRaises(BackendError):           # a tool was used: the log could not show what it sent
            parse_codex(codex_output({"id": "i", "type": "command_execution", "command": "ls"},
                                     {"id": "j", "type": "agent_message", "text": "x"}), "m-1")
        with self.assertRaises(BackendError):           # the turn failed, for example at a usage limit
            parse_codex(codex_output(usage=False, extra=[{"type": "turn.failed",
                                                          "error": {"message": "usage limit reached"}}]), "m-1")
        with self.assertRaises(BackendError):
            parse_codex(codex_output({"id": "j", "type": "agent_message", "text": "  "}), "m-1")
        with self.assertRaises(BackendError):
            parse_codex(codex_output({"id": "j", "type": "agent_message", "text": "x"}, usage=False), "m-1")

    def test_command(self):
        b = CodexBackend(role(backend="codex", model="gpt-x", thinking="off"), 10)
        cmd = b.command("C:/tmp/instructions.md")
        self.assertEqual(cmd[:2], ["codex", "exec"])
        self.assertIn("model_instructions_file=C:/tmp/instructions.md", cmd)
        self.assertIn("model_reasoning_effort=low", cmd)          # Codex has no "off"
        self.assertIn("include_environment_context=false", cmd)
        self.assertEqual(cmd[cmd.index("--model") + 1], "gpt-x")
        self.assertEqual(cmd[cmd.index("--sandbox") + 1], "read-only")
        self.assertIn("shell_tool", cmd)
        self.assertEqual(cmd[-1], "-")                              # the prompt comes on standard input


class Handler(BaseHTTPRequestHandler):
    seen = {}

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Handler.seen = {"path": self.path, "auth": self.headers.get("Authorization"), "body": body}
        out = {"model": "m-1-2026", "choices": [{"message": {"content": "hello"}, "finish_reason": "stop"}],
               "usage": {"prompt_tokens": 7, "completion_tokens": 2}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


class OpenAITest(unittest.TestCase):
    def test_chat_completions(self):
        server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            b = OpenAIBackend(role(base_url=f"http://127.0.0.1:{server.server_port}/v1", api_key="k"), 10)
            r = b.complete("SYS", [{"role": "user", "content": "hi"}])
        finally:
            server.shutdown()
            server.server_close()
        self.assertEqual((r.text, r.tokens_in, r.tokens_out, r.provider, r.raw_model),
                         ("hello", 7, 2, "127.0.0.1", "m-1-2026"))
        self.assertEqual(Handler.seen["path"], "/v1/chat/completions")
        self.assertEqual(Handler.seen["auth"], "Bearer k")
        self.assertEqual(Handler.seen["body"]["temperature"], 0)
        self.assertEqual(Handler.seen["body"]["messages"][0], {"role": "system", "content": "SYS"})


class SettingsTest(unittest.TestCase):
    def test_dotenv_and_fallbacks(self):
        with tempfile.TemporaryDirectory() as d:
            env_file = Path(d) / ".env"
            env_file.write_text("# comment\nELFMO_CLOUD_TOP_BASE_URL=https://top.example/v1\n"
                                "ELFMO_CLOUD_TOP_API_KEY='abc'\nELFMO_LOCAL_IS_STANDIN=true   # hosted\n"
                                "ELFMO_ATTACKER_A_MODEL=att-a\nELFMO_MAX_CALLS=7\n", encoding="utf-8")
            clean = {k: v for k, v in os.environ.items() if not k.startswith("ELFMO_")}
            with mock.patch.dict(os.environ, clean, clear=True):
                os.environ["ELFMO_MAX_CALLS"] = "9"           # the environment wins over .env
                s = load_settings(env_file)
        self.assertEqual(s.max_calls, 9)
        self.assertTrue(s.role("LOCAL").standin)
        a = s.role("ATTACKER_A")
        self.assertEqual((a.base_url, a.api_key, a.zone), ("https://top.example/v1", "abc", "cloud"))
        self.assertEqual(s.role("LOCAL").zone, "local")
        self.assertEqual([r.name for r in s.attackers()], ["ATTACKER_A"])

    def test_load_dotenv_missing_file(self):
        load_dotenv(Path("/nonexistent/.env"))


if __name__ == "__main__":
    unittest.main()


class OpenRouterTest(unittest.TestCase):
    """OpenRouter: the cost is asked for, the thinking setting reaches reasoning models, and the
    provider that served the call is kept."""

    def test_body_and_provider(self):
        b = OpenAIBackend(role(name="LOCAL", base_url="https://openrouter.ai/api/v1", model="qwen/x"), 5)
        body = b.body("sys", [{"role": "user", "content": "hi"}])
        self.assertEqual(body["reasoning"], {"enabled": False})
        self.assertEqual(body["usage"], {"include": True})
        low = OpenAIBackend(role(name="LOCAL", base_url="https://openrouter.ai/api/v1", model="q", thinking="low"), 5)
        self.assertEqual(low.body("s", [])["reasoning"], {"effort": "low"})
        plain = OpenAIBackend(role(base_url="http://127.0.0.1:1/v1"), 5)
        self.assertNotIn("reasoning", plain.body("s", []))
        answer = {"provider": "Nebius", "model": "qwen/x", "choices": [{"message": {"content": "ok"}}],
                  "usage": {"prompt_tokens": 5, "completion_tokens": 1, "cost": 1.5e-05}}

        class Resp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return json.dumps(answer).encode()

        with mock.patch("urllib.request.urlopen", return_value=Resp()):
            r = b.complete("sys", [{"role": "user", "content": "hi"}])
        self.assertEqual((r.text, r.provider, r.cost_usd), ("ok", "openrouter.ai/Nebius", 1.5e-05))

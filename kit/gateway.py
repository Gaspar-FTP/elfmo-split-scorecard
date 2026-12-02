"""The logged gateway. Every model call of the kit goes through it.

- local(): the LOCAL role. Logged to the stand-in log when ELFMO_LOCAL_IS_STANDIN is true.
- cloud(): any cloud role. Its request is logged for the outbound log.
- attacker(): the attacker models. Not task requests, so not in the outbound log.

The zone is a property of the configured role; callers cannot choose it. The
outbound and stand-in records of one unit are kept in its UnitCtx and written
by the runner when the unit finishes. Every call also goes to calls.jsonl at
once, which is also how the call cap counts calls already made in a run folder.
"""
import json
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from .backends import BackendError, Refused, make_backend
from .config import ROLE_CONFIG, Settings
from .contract import CONTRACT, canon, read_jsonl, sha


class CapReached(Exception):
    """The hard cap on model calls is reached."""


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def add_cost(total, cost):
    """Sum of costs; unknown (None) as soon as one part is unknown."""
    return None if total is None or cost is None else total + cost


@dataclass
class UnitCtx:
    """What one unit (case, variant, split, repeat) has sent and spent so far."""
    case_id: str
    variant: int
    split: str
    repeat: int
    outbound: list = field(default_factory=list)
    standin: list = field(default_factory=list)
    gate: list = field(default_factory=list)
    rounds: int = 0
    tokens: dict = field(default_factory=lambda: {"cloud_in": 0, "cloud_out": 0, "local_in": 0, "local_out": 0})
    cost_usd: dict = field(default_factory=lambda: {"cloud": 0.0, "local": 0.0, "attacker": 0.0})
    used_local: bool = False
    seconds_local: float = 0.0          # wall-clock in local-zone work (stand-in time with a stand-in)
    confidence: float | None = None     # set by a runner that knows its own confidence (rules)

    def key(self) -> dict:
        return {"case_id": self.case_id, "variant": self.variant, "split": self.split, "repeat": self.repeat}


class Gateway:
    def __init__(self, settings: Settings, run_dir: Path, run_id: str, fake_rule=None, canned=None,
                 backoff_s: float = 2.0):
        self.settings = settings
        self.run_dir = Path(run_dir)
        self.run_id = run_id
        self.fake_rule = fake_rule
        self.canned = canned
        self.backoff_s = backoff_s
        self.lock = threading.Lock()
        self.backends = {}
        self.calls_now = 0
        self.calls_before = len(read_jsonl(self.run_dir / "calls.jsonl"))

    # ---------------------------------------------------------------- public

    def local(self, step: str, system: str, messages: list, ctx: UnitCtx):
        cfg = self.settings.role("LOCAL")
        ctx.used_local = True
        rec = None
        if cfg.standin:
            rec = self._record(ctx, "local", cfg, step, system, messages, ctx.rounds + 1, len(ctx.standin) + 1)
            ctx.standin.append(rec)
        t0 = time.monotonic()
        reply = self._call(cfg, "local", step, system, messages, ctx, rec)
        # a local classifier reports its own inference time; the wall time would include loading the model
        ctx.seconds_local += reply.seconds if cfg.backend == "classifier" else time.monotonic() - t0
        ctx.tokens["local_in"] += reply.tokens_in or 0
        ctx.tokens["local_out"] += reply.tokens_out or 0
        ctx.cost_usd["local"] = add_cost(ctx.cost_usd["local"], self.cost(cfg, reply))
        return reply

    def cloud(self, role: str, step: str, system: str, messages: list, ctx: UnitCtx):
        cfg = self.settings.role(ROLE_CONFIG[role])
        if cfg.zone != "cloud":
            raise ValueError(f"role {role} is not a cloud role")
        ctx.rounds += 1
        rec = self._record(ctx, role, cfg, step, system, messages, ctx.rounds, len(ctx.outbound) + 1)
        ctx.outbound.append(rec)
        reply = self._call(cfg, role, step, system, messages, ctx, rec)
        ctx.tokens["cloud_in"] += reply.tokens_in or 0
        ctx.tokens["cloud_out"] += reply.tokens_out or 0
        ctx.cost_usd["cloud"] = add_cost(ctx.cost_usd["cloud"], self.cost(cfg, reply))
        return reply

    def attacker(self, config_role: str, system: str, messages: list, ctx: UnitCtx):
        cfg = self.settings.role(config_role)
        reply = self._call(cfg, "attacker", "attack", system, messages, ctx, None)
        ctx.cost_usd["attacker"] = add_cost(ctx.cost_usd["attacker"], self.cost(cfg, reply))
        return reply

    def cost(self, cfg, reply):
        """USD: the backend's own figure, else the configured list prices, else unknown."""
        if reply.cost_usd is not None:
            return reply.cost_usd
        if cfg.price_in is None or cfg.price_out is None or reply.tokens_in is None or reply.tokens_out is None:
            return None
        return (reply.tokens_in * cfg.price_in + reply.tokens_out * cfg.price_out) / 1e6

    # --------------------------------------------------------------- inside

    def _record(self, ctx, role, cfg, step, system, messages, rnd, seq) -> dict:
        """The outbound-log record, built before the call from exactly what is sent."""
        request = {"system": system, "messages": [dict(m) for m in messages]}
        return {"contract": CONTRACT, "run_id": self.run_id, **ctx.key(), "round": rnd, "seq": seq,
                "time": now(), "to": {"role": role, "model": cfg.require_model(), "provider": "unknown",
                                      "region": "unknown"},
                "step": step, "request": request, "tokens_in": None, "sha256": sha(canon(request))}

    def _backend(self, cfg):
        with self.lock:
            if cfg.name not in self.backends:
                self.backends[cfg.name] = make_backend(cfg, self.settings.timeout_s, self.fake_rule, self.canned)
            return self.backends[cfg.name]

    def _reserve(self):
        cap = self.settings.max_calls
        with self.lock:
            if self.calls_now >= cap or self.calls_before + self.calls_now >= cap:
                raise CapReached(f"the call cap of {cap} model calls is reached (ELFMO_MAX_CALLS); "
                                 "raise it and run the same command again to resume")
            self.calls_now += 1

    def _call(self, cfg, role, step, system, messages, ctx, rec):
        backend = self._backend(cfg)
        for attempt in range(3):                       # the first try and two retries
            self._reserve()
            try:
                reply = backend.complete(system, messages)
            except Refused as e:
                self._log_call(cfg, role, step, ctx, None, "refused", str(e))
                raise
            except BackendError as e:
                self._log_call(cfg, role, step, ctx, None, "error", str(e))
                if attempt == 2:
                    raise
                time.sleep(self.backoff_s * (4 ** attempt))
                continue
            if rec is not None:
                rec["to"]["provider"], rec["to"]["region"] = reply.provider, reply.region
                rec["tokens_in"] = reply.tokens_in
            self._log_call(cfg, role, step, ctx, reply, "ok", None)
            return reply

    def _log_call(self, cfg, role, step, ctx, reply, status, error):
        line = {"time": now(), **ctx.key(), "zone": cfg.zone, "role": role, "config_role": cfg.name,
                "model": cfg.require_model(), "step": step, "standin": cfg.standin,
                "provider": reply.provider if reply else "unknown", "region": reply.region if reply else "unknown",
                "raw_model": reply.raw_model if reply else None,
                "tokens_in": reply.tokens_in if reply else 0, "tokens_out": reply.tokens_out if reply else 0,
                "cost_usd": self.cost(cfg, reply) if reply else None,
                "seconds": reply.seconds if reply else None, "status": status, "error": error}
        with self.lock:
            with (self.run_dir / "calls.jsonl").open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(line, ensure_ascii=False) + "\n")

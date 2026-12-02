"""Settings from the environment, after loading a .env file if there is one."""
import os
from dataclasses import dataclass
from pathlib import Path

CONFIG_ROLES = ("CLOUD_TOP", "CLOUD_OPEN_EU", "LOCAL", "ATTACKER_A", "ATTACKER_B")
BACKENDS = ("openai", "omp", "fake", "classifier")

# Contract role -> the configured model that plays it. The planner is the top model.
ROLE_CONFIG = {"cloud_top": "CLOUD_TOP", "cloud_open_eu": "CLOUD_OPEN_EU",
               "planner": "CLOUD_TOP", "local": "LOCAL"}


class ConfigError(Exception):
    pass


def load_dotenv(path: Path = Path(".env")) -> None:
    """Read KEY=VALUE lines into os.environ. Variables already set win."""
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip().removeprefix("export ").strip(), value.strip()
        if value[:1] in ("'", '"') and value[-1:] == value[:1] and len(value) > 1:
            value = value[1:-1]
        elif " #" in value:
            value = value.split(" #", 1)[0].rstrip()
        os.environ.setdefault(key, value)


def _env(name: str, default=None):
    value = os.environ.get(name, "").strip()
    return value if value else default


def _float(name: str):
    value = _env(name)
    if value is None:
        return None
    try:
        return float(value)
    except ValueError:
        raise ConfigError(f"{name} must be a number, got {value!r}")


def _bool(name: str, default=False) -> bool:
    value = _env(name)
    return default if value is None else value.lower() in ("1", "true", "yes", "on")


@dataclass
class RoleConfig:
    """One configured model endpoint."""
    name: str                 # CLOUD_TOP, LOCAL, ...
    backend: str
    model: str | None
    base_url: str | None
    api_key: str | None
    price_in: float | None    # USD per million tokens
    price_out: float | None
    thinking: str
    standin: bool
    labels: str | None = None   # classifier backend: model label -> answer word, "LABEL_1=scam,..."

    @property
    def zone(self) -> str:
        """The zone belongs to the endpoint: LOCAL is local, every other role is cloud."""
        return "local" if self.name == "LOCAL" else "cloud"

    def require_model(self) -> str:
        if not self.model:
            if self.backend == "fake":
                return "fake-" + self.name.lower().replace("_", "-")
            raise ConfigError(f"ELFMO_{self.name}_MODEL is not set")
        return self.model


@dataclass
class Settings:
    roles: dict
    max_calls: int
    concurrency: int
    timeout_s: float
    partner: str
    usd_to_eur: float | None
    facts_path: Path
    data_class: str

    def role(self, name: str) -> RoleConfig:
        return self.roles[name]

    def attackers(self) -> list:
        """The attacker roles that have a model (or run on the fake backend)."""
        return [r for r in (self.roles["ATTACKER_A"], self.roles["ATTACKER_B"])
                if r.model or r.backend == "fake"]

    def uses_omp(self) -> bool:
        return any(r.backend == "omp" for r in self.roles.values())


def load_settings(dotenv: Path = Path(".env")) -> Settings:
    load_dotenv(dotenv)
    default_backend = _env("ELFMO_BACKEND", "openai")
    roles = {}
    for name in CONFIG_ROLES:
        backend = _env(f"ELFMO_{name}_BACKEND", default_backend)
        if backend not in BACKENDS:
            raise ConfigError(f"backend for {name} must be one of {', '.join(BACKENDS)}, got {backend!r}")
        base_url = _env(f"ELFMO_{name}_BASE_URL")
        api_key = _env(f"ELFMO_{name}_API_KEY")
        if name.startswith("ATTACKER"):          # attackers fall back to the top model's endpoint
            base_url = base_url or _env("ELFMO_CLOUD_TOP_BASE_URL")
            api_key = api_key or _env("ELFMO_CLOUD_TOP_API_KEY")
        roles[name] = RoleConfig(
            name=name, backend=backend, model=_env(f"ELFMO_{name}_MODEL"),
            base_url=base_url, api_key=api_key,
            price_in=_float(f"ELFMO_{name}_PRICE_IN"), price_out=_float(f"ELFMO_{name}_PRICE_OUT"),
            thinking=_env(f"ELFMO_{name}_THINKING", "off"),
            standin=name == "LOCAL" and _bool("ELFMO_LOCAL_IS_STANDIN"),
            labels=_env(f"ELFMO_{name}_LABELS"))
    try:
        max_calls = int(_env("ELFMO_MAX_CALLS", "1500"))
        concurrency = max(1, int(_env("ELFMO_CONCURRENCY", "3")))
        timeout_s = float(_env("ELFMO_TIMEOUT_S", "300"))
    except ValueError as e:
        raise ConfigError(f"bad number in settings: {e}")
    return Settings(roles=roles, max_calls=max_calls, concurrency=concurrency, timeout_s=timeout_s,
                    partner=_env("ELFMO_PARTNER", "unknown"), usd_to_eur=_float("ELFMO_USD_TO_EUR"),
                    facts_path=Path(_env("ELFMO_FACTS", "factcard.facts.json")),
                    data_class=_env("ELFMO_DATA_CLASS", "synthetic"))

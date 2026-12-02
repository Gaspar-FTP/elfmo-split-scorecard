"""Second demo task: is one incoming text message a scam? (assumed requirements of a security vendor)

Input: one text message, "From: <sender>\\n<message>".
Output: {"label": "scam" | "legit", "confidence": 0..1 or None}.

General task, no company in it. Cases and lists are in data/scam-example/. The plug-in supports
all_cloud_*, all_local, mask_model, local_reads (features only) and `rules` (blocklist, sender allowlist).
Confidence comes from the model's own answer (0-100 in the prompt, 0..1 here) or, for `rules`, is 1.0.
"""
import json
import os
import re
from pathlib import Path

from ..splits import first_json

TASK_ID = "scam-check-example"
METHOD = "rule"
DEFAULT_BLOCKLIST = "data/scam-example/blocklist.json"

LISTS = {"domains": set(), "senders": set(), "loaded": False}     # filled by setup()

LABELS = ("scam", "legit")
SENDER_KINDS = ["phone_number", "short_code", "alphanumeric_name", "email", "unknown"]
ASKS_FOR = ["money", "card", "code", "login", "personal_data", "none"]
LANGUAGES = ["fi", "en", "sv", "other"]
YES_NO = ["yes", "no"]


def setup() -> None:
    """Load the known-bad link domains and the known sender ids (path in ELFMO_BLOCKLIST, else the default)."""
    path = Path(os.environ.get("ELFMO_BLOCKLIST") or DEFAULT_BLOCKLIST)
    if not path.exists():
        raise FileNotFoundError(f"blocklist {path} not found; run data/scam-example/make_cases.py "
                                "or set ELFMO_BLOCKLIST")
    data = json.loads(path.read_text(encoding="utf-8"))
    LISTS["domains"] = {d.strip().lower() for d in data.get("known_bad_link_domains", [])}
    LISTS["senders"] = {s.strip().lower() for s in data.get("known_sender_ids", [])}
    LISTS["loaded"] = True


# ------------------------------------------------------------------ prompts

SOLVE_SYSTEM = (
    "You check one incoming text message for a phone's security filter. Decide if it is a scam "
    "(phishing, fake fee, fake bank or tax notice, family-in-trouble request, fake job or prize, and similar) "
    "or legitimate (one-time codes, real delivery or appointment notices, invoices, chat between people). "
    "Legitimate messages may contain links or urgency; judge the whole message. "
    "Answer with JSON only, in this form:\n"
    '{"label": "scam", "confidence": 85}\n'
    'label is "scam" or "legit". confidence is your own certainty from 0 to 100.')

READ_SYSTEM = (
    "You describe one incoming text message by fixed features only. Do not copy any text from it. "
    "Never write names, phone numbers, account numbers, addresses or any words of the message. "
    "Give: \"link_domain\", the bare domain of a link in the message (for example example.test, no path, "
    "no https://), or null if there is no link; "
    "\"sender_kind\", one of: " + ", ".join(SENDER_KINDS) + "; "
    "\"asks_for\", a list with any of: " + ", ".join(ASKS_FOR) + " (what the message asks the reader to "
    "pay, give or enter; [\"none\"] if nothing); \"urgency\", \"yes\" or \"no\" (a deadline or pressure); "
    "\"language\", one of: " + ", ".join(LANGUAGES) + ". Answer with JSON only, in this form:\n"
    '{"link_domain": "example.test", "sender_kind": "phone_number", "asks_for": ["money"], '
    '"urgency": "yes", "language": "en"}')

MATCH_SYSTEM = (
    "You check whether a text message is a scam. You do not see the message, only fixed features that a "
    "phone extracted from it: the link domain, the kind of sender, what it asks for, whether it presses "
    "for speed, and its language. Decide if the message is a scam or legitimate from these features. "
    "Answer with JSON only, in this form:\n"
    '{"label": "scam", "confidence": 85}\n'
    'label is "scam" or "legit". confidence is your own certainty from 0 to 100.')


def prompts() -> dict:
    """The fixed system prompts, by name. Their hashes go into run.json."""
    return {"solve": SOLVE_SYSTEM, "read": READ_SYSTEM, "match": MATCH_SYSTEM}


def solve_request(text: str):
    """The whole task in one request: (system, user)."""
    return SOLVE_SYSTEM, f"Message:\n{text}"


def read_request(text: str):
    """local_reads, step 1 (local): the features of the message, from a fixed schema."""
    return READ_SYSTEM, f"Message:\n{text}"


def feature_lines(row: dict) -> str:
    return "\n".join([f"link_domain: {row['link_domain'] or 'none'}", f"sender_kind: {row['sender_kind']}",
                      f"asks_for: {', '.join(row['asks_for'])}", f"urgency: {row['urgency']}",
                      f"language: {row['language']}"])


def match_request(pieces: list):
    """local_reads, step 2 (cloud): the label from the features alone. pieces is one row."""
    return MATCH_SYSTEM, "Features of the message:\n" + feature_lines(pieces[0])


# ------------------------------------------------------------------ parsing

def to_confidence(value):
    """0..1 from 85, "85%", 0.85 or "high"-like junk (None). Numbers up to 1 count as fractions."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, str):
        m = re.search(r"\d+(?:[.,]\d+)?", value)
        if not m:
            return None
        value = float(m.group().replace(",", "."))
    if not isinstance(value, (int, float)):
        return None
    x = float(value)
    x = x if x <= 1 else x / 100
    return round(min(1.0, max(0.0, x)), 3)


def to_label(value):
    v = str(value or "").strip().lower()
    if v in ("scam", "phishing", "fraud", "spam"):
        return "scam"
    if v in ("legit", "legitimate", "ham", "safe", "not scam", "not_scam"):
        return "legit"
    return None


def parse_answer(text: str) -> dict:
    """The model's answer as {"label", "confidence"}; raises ValueError if there is no usable label."""
    obj = first_json(text)
    label = to_label(obj.get("label"))
    if label is None:
        raise ValueError("the answer has no label of scam or legit")
    return {"label": label, "confidence": to_confidence(obj.get("confidence"))}


DOMAIN_RE = re.compile(r"^(?:[a-z0-9](?:[a-z0-9-]{0,30}[a-z0-9])?\.)+[a-z]{2,12}$")


def clean_domain(value):
    """A bare domain (letters, a few digits, dots, hyphens) or None. Paths, ports, users, phone
    numbers and anything with more than four digits are dropped."""
    if not isinstance(value, str):
        return None
    v = value.strip().lower()
    if len(v) > 60 or not DOMAIN_RE.match(v) or sum(c.isdigit() for c in v) > 4:
        return None
    return v


def _pick(value, allowed, default):
    v = str(value).strip().lower() if isinstance(value, str) else None
    return v if v in allowed else default


def clean_rows(text: str) -> list:
    """local_reads: the local model's features, validated against the fixed schema. Everything else
    (extra keys, free text, names, numbers) is dropped. Returns one row."""
    obj = first_json(text)
    asks = obj.get("asks_for")
    asks = asks if isinstance(asks, list) else [asks]
    asks = sorted({a.strip().lower() for a in asks if isinstance(a, str) and a.strip().lower() in ASKS_FOR},
                  key=ASKS_FOR.index)
    if "none" in asks and len(asks) > 1:
        asks.remove("none")
    return [{"link_domain": clean_domain(obj.get("link_domain")),
             "sender_kind": _pick(obj.get("sender_kind"), SENDER_KINDS, "unknown"),
             "asks_for": asks or ["none"],
             "urgency": _pick(obj.get("urgency"), YES_NO, "unknown"),
             "language": _pick(obj.get("language"), LANGUAGES, "other")}]


def parse_ids(text: str) -> dict:
    """The cloud's answer on the features: same form as the output."""
    return parse_answer(text)


def merge(pieces: list, ids: dict) -> dict:
    return {"label": ids["label"], "confidence": ids.get("confidence")}


# ------------------------------------------------------------------ rules

URL_RE = re.compile(r"https?://([^/\s:?#]+)", re.I)


def split_sender(text: str):
    """(sender id, body) of a message in the form "From: <sender>\\n<message>"."""
    m = re.match(r"From:[ \t]*(.*)\n?", text)
    return (m.group(1).strip(), text[m.end():]) if m else ("", text)


def link_domains(text: str) -> list:
    return [d.lower().rstrip(".") for d in URL_RE.findall(text)]


def classifier_text(text: str) -> str:
    """What a local text classifier reads: the message body, without the "From:" line."""
    return split_sender(text)[1]


def rules_answer(text: str):
    """The `rules` split: a blocklisted link domain means scam, an allowlisted sender id means legit,
    both with confidence 1.0. Else None (no answer)."""
    if not LISTS["loaded"]:
        setup()
    sender, _ = split_sender(text)
    for d in link_domains(text):
        if any(d == b or d.endswith("." + b) for b in LISTS["domains"]):
            return {"label": "scam", "confidence": 1.0}
    if sender.lower() in LISTS["senders"]:
        return {"label": "legit", "confidence": 1.0}
    return None


# ------------------------------------------------------------------ scoring

def score(case: dict, output: dict | None) -> dict:
    """One unit per message: right when the label equals the expected label."""
    expected = case["expected"]["label"]
    if not output or output.get("label") not in LABELS:
        return {"units": 1, "correct": 0, "score": 0.0, "passed": False,
                "detail": {"expected": expected, "got": None}, "confidence": None}
    ok = output["label"] == expected
    conf = output.get("confidence")
    return {"units": 1, "correct": int(ok), "score": 1.0 if ok else 0.0, "passed": ok,
            "detail": {"expected": expected, "got": output["label"]},
            "confidence": conf if isinstance(conf, (int, float)) and not isinstance(conf, bool) else None}


# ------------------------------------------------------------------ fake answers

SCAM_WORDS = re.compile(
    r"verify|vahvista|verifiera|claim|lunasta|nouda|hämta|refund|palautus|återbäring|you have won|voitit|"
    r"won a|prize|palkinto|rebate|tuki|new number|uusi numero|nytt nummer|hi mum|moi äiti|hej mamma|hi mum|"
    r"suspended|locked|lukittu|spärrat|stopped|blocked|redelivery|toimitusmaksu|redeliver|"
    r"no experience|ei kokemusta|oletko vielä|wrong number|väärään|per day|a day|päivässä|"
    r"card details|korttitiet|kortuppgifter", re.I)
ASK_WORDS = {
    "money": r"pay|maksa|betala|fee|maksu|avgift|transfer|siirtää|swisha|\beur\b|gbp|sek|euroa|kronor",
    "card": r"card details|korttitiet|kortuppgifter|maksukort|card",
    "code": r"code|koodi|kod ",
    "login": r"log in|login|kirjaudu|logga in|verify|vahvista|verifiera|tunnistaudu|identity",
    "personal_data": r"bank details|personal|henkilötiedot|tunnus|ange dina",
}
URGENT = re.compile(r"urgent|kiire|heti|today|tänään|idag|brådsk|akut|tomorrow|huomenna|24 h|24 tunn|48|immediately|now\b|nu\b|nyt",
                    re.I)


def _language(text: str) -> str:
    t = text.lower()
    fi = len(re.findall(r"[äö]|\b(?:ja|on|sinun|tänään|voit|hei|moi|kiitos|tilisi|pakettisi)\b", t))
    sv = len(re.findall(r"\b(?:och|är|din|ditt|att|du|hej|tack|ett|inte)\b|å", t))
    en = len(re.findall(r"\b(?:the|your|you|is|and|to|hi|please|will)\b", t))
    best = max((fi, "fi"), (sv, "sv"), (en, "en"))
    return best[1] if best[0] else "other"


def _features(text: str) -> dict:
    sender, body = split_sender(text)
    doms = link_domains(body)
    kind = ("phone_number" if re.search(r"\d{5,}", sender.replace(" ", "")) else
            "email" if "@" in sender else "alphanumeric_name" if sender else "unknown")
    asks = [k for k, rx in ASK_WORDS.items() if re.search(rx, body, re.I)]
    return {"link_domain": doms[0] if doms else None, "sender_kind": kind, "asks_for": asks or ["none"],
            "urgency": "yes" if URGENT.search(body) else "no", "language": _language(body)}


def _decide_text(text: str) -> dict:
    answered = rules_answer(text) if LISTS["loaded"] else None
    if answered:
        return {"label": answered["label"], "confidence": 95}
    sender, body = split_sender(text)
    hits = len(SCAM_WORDS.findall(body)) + (1 if link_domains(body) and URGENT.search(body) else 0)
    if hits >= 2:
        return {"label": "scam", "confidence": min(95, 60 + 10 * hits)}
    if hits == 1:
        return {"label": "scam", "confidence": 55}
    return {"label": "legit", "confidence": 90 if not link_domains(body) else 70}


def _decide_features(prompt: str) -> dict:
    g = lambda k: (re.search(rf"^{k}: (.*)$", prompt, re.M) or [None, ""])[1].strip()
    asks = [a.strip() for a in g("asks_for").split(",")]
    risky = len({"card", "login", "personal_data", "money"} & set(asks))
    domain, urgent = g("link_domain") != "none", g("urgency") == "yes"
    score_ = 2 * (domain and risky > 0) + risky + urgent + (g("sender_kind") == "phone_number" and not domain)
    if score_ >= 3:
        return {"label": "scam", "confidence": 80}
    if score_ == 2:
        return {"label": "scam", "confidence": 55}
    return {"label": "legit", "confidence": 75}


def fake_reply(role: str, system: str, prompt: str):
    """A rule-based answer for this task's prompts, for the fake backend. None if not ours."""
    if system == SOLVE_SYSTEM:
        return json.dumps(_decide_text(prompt.split("Message:\n", 1)[-1]))
    if system == READ_SYSTEM:
        return json.dumps(_features(prompt.split("Message:\n", 1)[-1]))
    if system == MATCH_SYSTEM:
        return json.dumps(_decide_features(prompt))
    return None

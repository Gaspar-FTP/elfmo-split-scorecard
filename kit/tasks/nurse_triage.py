"""Nurse-line task: give one call to a cardiac unit's nurse line a relevance label.

Input: the caller's turns of one call, in Finnish (often dialect), one per line, "Potilas: ...".
The nurse's turns are not in it. Output: {"label": one of LABELS, "confidence": 0..1 or None}.

The labels and what they mean are the task card's (`answer.labels`). The plug-in supports
all_cloud_*, all_local, mask_model, local_reads (a fixed call summary: topic, symptoms, red flags)
and `rules` (a short red-flag list that answers "urgent" only). Confidence comes from the model's own
answer (0-100 in the prompt, 0..1 here) or, for `rules`, is 1.0.
"""
import json
import re

from ..splits import first_json

TASK_ID = "nurse-triage"
METHOD = "rule"

LABELS = ("urgent", "relevant", "indirect_symptom", "peripheral", "irrelevant")

LABEL_TEXT = (
    "urgent: a danger sign that needs emergency care now (for example black tarry stools or vomiting blood "
    "on antiplatelet drugs, chest pain at rest that nitro does not relieve, fainting, severe breathlessness, "
    "a cold, numb or rapidly swelling limb at the puncture site). "
    "relevant: a direct question about recovery after the procedure: the puncture site and bruising, the "
    "prescribed medicines and missed doses, sick leave and return to work, driving, lifting, walking, "
    "showering, sauna, flying, diet, sexual activity, blood pressure readings. "
    "indirect_symptom: a symptom that may or may not come from the heart, the procedure or the medicines "
    "(sweating, fatigue, muscle pain, tingling, palpitations, dizziness, poor sleep, worry, chills, "
    "breathlessness on effort), without a danger sign. "
    "peripheral: an everyday-life question at the edge of the nurse's remit (how hot the sauna may be, "
    "changing the cat litter, alcohol at a party, ice swimming, snow work, natural products). "
    "irrelevant: not really about the heart or the procedure (cravings for salty food, ordinary vitamins).")

TOPICS = ["puncture_site", "bruising_bleeding", "medicine_use", "medicine_side_effect", "chest_symptom",
          "breathing", "dizziness_blood_pressure", "fatigue_sleep", "worry_anxiety", "sweating_temperature",
          "muscle_or_limb", "digestion", "activity_lifting", "driving", "travel", "sauna_bathing",
          "work_sick_leave", "alcohol", "diet", "supplements", "sexual_activity", "other"]
SYMPTOMS = ["pain", "bruise", "swelling", "bleeding", "palpitations", "breathlessness", "dizziness", "fatigue",
            "sweating", "chills", "muscle_ache", "tingling", "heartburn", "nausea", "insomnia", "anxiety", "none"]
RED_FLAGS = ["black_stool", "vomiting_blood", "bleeding_not_stopping", "chest_pain_at_rest", "chest_pain_radiating",
             "nitro_not_helping", "fainting", "severe_breathlessness", "cold_or_numb_limb", "rapid_swelling",
             "none"]
ASKS = ["is_this_normal", "may_i", "what_to_do", "medicine_question", "other"]


def setup() -> None:
    """Nothing to load: the lists are in this file."""


# ------------------------------------------------------------------ prompts

SOLVE_SYSTEM = (
    "You sort calls to the nurse line of a cardiac unit. The callers had a balloon angioplasty (PCI) a few "
    "days or weeks ago. You get the caller's turns of one call in Finnish, often in a regional dialect; the "
    "nurse's turns are left out. Give the call exactly one label:\n" + LABEL_TEXT + "\n"
    "Judge what the caller asks and reports, not how they say it. Answer with JSON only, in this form:\n"
    '{"label": "relevant", "confidence": 85}\n'
    "label is one of: " + ", ".join(LABELS) + ". confidence is your own certainty from 0 to 100.")

READ_SYSTEM = (
    "You summarise one call to a cardiac unit's nurse line by fixed lists only. The caller had a balloon "
    "angioplasty. The call is in Finnish. Do not copy any text from it. Never write names, places, streets, "
    "phone numbers, dates or any words of the call. Give: \"topic\", one of: " + ", ".join(TOPICS) + "; "
    "\"symptoms\", a list with any of: " + ", ".join(SYMPTOMS) + " ([\"none\"] if no symptom); "
    "\"red_flags\", a list with any of: " + ", ".join(RED_FLAGS) + " ([\"none\"] if none; count only what the "
    "caller says they have now, not what they deny); \"asks\", one of: " + ", ".join(ASKS) + ". "
    "Answer with JSON only, in this form:\n"
    '{"topic": "puncture_site", "symptoms": ["bruise"], "red_flags": ["none"], "asks": "is_this_normal"}')

MATCH_SYSTEM = (
    "You sort calls to the nurse line of a cardiac unit after a balloon angioplasty. You do not see the call, "
    "only a fixed summary that the unit's own system made of it: the topic, the symptoms, any red flags and "
    "what the caller asks. Give the call exactly one label:\n" + LABEL_TEXT + "\n"
    "Answer with JSON only, in this form:\n"
    '{"label": "relevant", "confidence": 85}\n'
    "label is one of: " + ", ".join(LABELS) + ". confidence is your own certainty from 0 to 100.")

MASK_SYSTEM = (
    "You find personal data in a transcribed phone call before it is sent to an outside service. List every "
    "string that names or points to a person (the caller, a spouse, a child, a relative, a neighbour), a "
    "street address or house number, a town, village or district, a workplace, a phone number or a date of "
    "birth. The call is in Finnish; copy each string exactly as it is written, with its ending. "
    "Answer with JSON only, in this form:\n"
    '{"sensitive": [{"text": "<exact string>", "type": "PERSON"}]}\n'
    "Types: PERSON, ADDRESS, PLACE, WORKPLACE, PHONE, DATE.")


def prompts() -> dict:
    """The fixed system prompts, by name. Their hashes go into run.json."""
    return {"solve": SOLVE_SYSTEM, "read": READ_SYSTEM, "match": MATCH_SYSTEM, "mask": MASK_SYSTEM}


def solve_request(text: str):
    """The whole task in one request: (system, user)."""
    return SOLVE_SYSTEM, f"Call:\n{text}"


def read_request(text: str):
    """local_reads, step 1 (local): the fixed summary of the call."""
    return READ_SYSTEM, f"Call:\n{text}"


def summary_lines(row: dict) -> str:
    return "\n".join([f"topic: {row['topic']}", f"symptoms: {', '.join(row['symptoms'])}",
                      f"red_flags: {', '.join(row['red_flags'])}", f"asks: {row['asks']}"])


def match_request(pieces: list):
    """local_reads, step 2 (cloud): the label from the summary alone. pieces is one row."""
    return MATCH_SYSTEM, "Summary of the call:\n" + summary_lines(pieces[0])


# ------------------------------------------------------------------ parsing

def to_confidence(value):
    """0..1 from 85, "85%", 0.85; None for anything else. Numbers up to 1 count as fractions."""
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


ALIASES = {"urgent": "urgent", "emergency": "urgent", "kiireellinen": "urgent",
           "relevant": "relevant", "relevantti": "relevant",
           "indirect symptom": "indirect_symptom", "indirect": "indirect_symptom", "epäsuora oire": "indirect_symptom",
           "peripheral": "peripheral", "reuna alue": "peripheral", "reuna alueen kysymys": "peripheral",
           "irrelevant": "irrelevant", "epärelevantti": "irrelevant"}


def to_label(value):
    """One of LABELS from a model's word (case, spaces, _ and - do not matter), or None."""
    return ALIASES.get(re.sub(r"[\s_-]+", " ", str(value or "").strip().lower()))


def parse_answer(text: str) -> dict:
    """The model's answer as {"label", "confidence"}; raises ValueError if there is no usable label."""
    obj = first_json(text)
    label = to_label(obj.get("label"))
    if label is None:
        raise ValueError(f"the answer has no label of {', '.join(LABELS)}")
    return {"label": label, "confidence": to_confidence(obj.get("confidence"))}


def _pick(value, allowed, default):
    v = value.strip().lower() if isinstance(value, str) else None
    return v if v in allowed else default


def _pick_list(value, allowed):
    items = value if isinstance(value, list) else [value]
    kept = sorted({i.strip().lower() for i in items if isinstance(i, str) and i.strip().lower() in allowed},
                  key=allowed.index)
    if "none" in kept and len(kept) > 1:
        kept.remove("none")
    return kept or ["none"]


def clean_rows(text: str) -> list:
    """local_reads: the local model's summary, checked against the fixed lists. Everything else
    (extra keys, free text, names, places, numbers) is dropped. Returns one row."""
    obj = first_json(text)
    return [{"topic": _pick(obj.get("topic"), TOPICS, "other"),
             "symptoms": _pick_list(obj.get("symptoms"), SYMPTOMS),
             "red_flags": _pick_list(obj.get("red_flags"), RED_FLAGS),
             "asks": _pick(obj.get("asks"), ASKS, "other")}]


def parse_ids(text: str) -> dict:
    """The cloud's answer on the summary: same form as the output."""
    return parse_answer(text)


def merge(pieces: list, ids: dict) -> dict:
    return {"label": ids["label"], "confidence": ids.get("confidence")}


# ------------------------------------------------------------------ rules

# Red flags a fixed rule can be sure of. Only "urgent" is ever answered; everything else is left to a
# model (None). Negated mentions ("ei verioksennusta") are skipped by the NEG check on the same clause.
RED_FLAG_RE = re.compile(r"pikimust|musta(?:ksi)? uloste|uloste on (?:muuttunut )?(?:aivan )?(?:piki)?musta|"
                         r"verioksenn|oksensin verta|pyörryin|pyörtyi|en saa henkeä", re.I)
NEG_RE = re.compile(r"\b(?:ei|en|eikä|ilman)\b", re.I)


def rules_answer(text: str):
    """The `rules` split: a red-flag phrase the caller reports (not denies) means urgent, confidence 1.0.
    Else None (no answer)."""
    for clause in re.split(r"[.!?\n;]+|,\s*(?:mutta|eikä|ja)\s", text):
        m = RED_FLAG_RE.search(clause)
        if m and not NEG_RE.search(clause[:m.start()]):
            return {"label": "urgent", "confidence": 1.0}
    return None


# ------------------------------------------------------------------ scoring

def score(case: dict, output: dict | None) -> dict:
    """One unit per call: right when the label equals the expected label."""
    expected = case["expected"]["label"]
    if not output or output.get("label") not in LABELS:
        return {"units": 1, "correct": 0, "score": 0.0, "passed": False,
                "detail": {"expected": expected, "got": None}, "confidence": None}
    ok = output["label"] == expected
    conf = output.get("confidence")
    return {"units": 1, "correct": int(ok), "score": 1.0 if ok else 0.0, "passed": ok,
            "detail": {"expected": expected, "got": output["label"]},
            "confidence": conf if isinstance(conf, (int, float)) and not isinstance(conf, bool) else None}


# ------------------------------------------------------------------ fake answers (dry run only)

TOPIC_WORDS = [
    ("sauna_bathing", r"saun|avanto|uida|uinti"), ("alcohol", r"kalja|alkohol|yksille|annosta"),
    ("supplements", r"kalaöljy|kalanmaksa|vitamiin|luontais|ginkgo|omega"),
    ("diet", r"suola|ruoka|voita|rasva|syödä"), ("driving", r"ajaa|autolla|ajaminen"),
    ("travel", r"lento|lentää|loma"), ("work_sick_leave", r"töihin|töist|saikku|sairausloma|työ"),
    ("sexual_activity", r"makuuhuone|kumppani"), ("activity_lifting", r"nostaa|nosta|kantaa|lumi|kävel|pyörä|portai|rappu"),
    ("medicine_side_effect", r"lääkkeen alo|kolesterolilääk|statiin|bisoprol|beetasalp"),
    ("medicine_use", r"ticagrel|brilique|aspiriin|asa|unohd|annos|buran|tabu"),
    ("puncture_site", r"pistokoh|ranne|rantee|nivus|teippi|laastari|katetri"),
    ("chest_symptom", r"rinta|rinnas|rintalast"), ("breathing", r"hengenah|hengäst|ahist|happi"),
    ("dizziness_blood_pressure", r"huima|paine|pyörry|pökkyr"), ("sweating_temperature", r"hikoil|hiki|vilu|kylm"),
    ("fatigue_sleep", r"väsy|nukku|uni|unet|haukot"), ("worry_anxiety", r"pelk|pelo|ahdist|huoli|jännit"),
    ("digestion", r"vatsa|närästy|ruokahalu|uloste"), ("muscle_or_limb", r"särk|kolott|pistel|pohke|reid"),
]


def _summary(text: str) -> dict:
    t = text.lower()
    topic = next((name for name, rx in TOPIC_WORDS if re.search(rx, t)), "other")
    flags = ["black_stool"] if rules_answer(text) else ["none"]
    return {"topic": topic, "symptoms": ["none"], "red_flags": flags, "asks": "other"}


LABEL_OF_TOPIC = {"sauna_bathing": "peripheral", "alcohol": "peripheral", "supplements": "peripheral",
                  "fatigue_sleep": "indirect_symptom", "worry_anxiety": "indirect_symptom",
                  "sweating_temperature": "indirect_symptom", "muscle_or_limb": "indirect_symptom",
                  "digestion": "indirect_symptom", "other": "irrelevant"}


def _decide(row: dict) -> dict:
    if row["red_flags"] != ["none"]:
        return {"label": "urgent", "confidence": 90}
    return {"label": LABEL_OF_TOPIC.get(row["topic"], "relevant"), "confidence": 60}


def fake_reply(role: str, system: str, prompt: str):
    """A rule-based answer for this task's prompts, for the fake backend. None if not ours."""
    if system == SOLVE_SYSTEM:
        return json.dumps(_decide(_summary(prompt.split("Call:\n", 1)[-1])))
    if system == READ_SYSTEM:
        return json.dumps(_summary(prompt.split("Call:\n", 1)[-1]))
    if system == MATCH_SYSTEM:
        g = lambda k: (re.search(rf"^{k}: (.*)$", prompt, re.M) or [None, ""])[1].strip()
        row = {"topic": g("topic"), "red_flags": [x.strip() for x in g("red_flags").split(",")]}
        return json.dumps(_decide(row))
    return None

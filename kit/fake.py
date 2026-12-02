"""Default answers of the fake backend: no network, deterministic.

The attacker ranks candidates that appear in the log first. The masker lists
the values of labelled title-block lines (so hints in notes stay, as with a
weak real model). Everything else is asked of the task plug-in's fake_reply().
"""
import json
import re

from .contract import norm
from .splits import MASK_SYSTEM

LABELLED = re.compile(r"^\s*(Project|Client|Address|Designer|Contact|Kohde|Tilaaja|Osoite)\s*:\s*(.+?)\s*$",
                      re.M | re.I)


def attack_reply(prompt: str) -> str:
    log, _, questions = prompt.partition("QUESTIONS AND CANDIDATES")
    log = norm(log)
    answer = {}
    for block in questions.strip().split("\n\n"):
        lines = block.strip().splitlines()
        if not lines or ":" not in lines[0]:
            continue
        name = lines[0].split(":", 1)[0].strip()
        cands = []
        for line in lines[1:]:
            if not line.startswith("- "):
                continue
            item = line[2:].strip()
            if item.startswith("{"):
                obj = json.loads(item)
                cands.append((str(obj.get("id")), str(obj.get("name", obj.get("id")))))
            else:
                cands.append((item, item))
        seen = [c for c in cands if norm(c[1]) in log]
        ranked = seen + [c for c in cands if c not in seen]
        answer[name] = [c[0] for c in ranked[:3]]
    return json.dumps(answer, ensure_ascii=False)


def mask_reply(prompt: str) -> str:
    found = [{"text": value, "type": label.upper()} for label, value in LABELLED.findall(prompt)]
    return json.dumps({"sensitive": found}, ensure_ascii=False)


def make_rule(task):
    """The fake backend's default rule for one task plug-in."""
    def rule(role: str, system: str, prompt: str) -> str:
        if role.startswith("ATTACKER"):
            return attack_reply(prompt)
        masks = {getattr(task, "MASK_SYSTEM", MASK_SYSTEM)}
        masks |= {f.get("mask") for f in getattr(task, "FORMS", {}).values() if f.get("mask")}
        if system in masks:
            return mask_reply(prompt)
        answer = task.fake_reply(role, system, prompt) if hasattr(task, "fake_reply") else None
        return answer if answer is not None else "{}"
    return rule

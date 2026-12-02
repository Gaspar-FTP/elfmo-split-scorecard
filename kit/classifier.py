"""Classifier backend: a small local text classifier (Hugging Face transformers, CPU) as the local model.

A classifier is not a chat model: it gives one answer word and a probability per message. It can play
the local model only in `all_local`, where the runner sends it the case text (the plug-in's
`classifier_text(text)` if it has one) and the plug-in parses its answer, {"label": <word>, "confidence":
<probability of that word>}. The model's own labels are mapped to the task's answer words with
ELFMO_LOCAL_LABELS, for example "LABEL_0=legit,LABEL_1=scam". Runs on this machine; no network once
the model is downloaded. `transformers` (and `torch`) are needed only when this backend is used.
"""
import json
import threading
import time

from .backends import BackendError, Reply
from .config import RoleConfig


def parse_labels(spec: str | None) -> dict:
    """"LABEL_0=legit, LABEL_1=scam" -> {"LABEL_0": "legit", "LABEL_1": "scam"}; empty -> {}."""
    out = {}
    for part in (spec or "").split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            if k.strip() and v.strip():
                out[k.strip()] = v.strip()
    return out


def hf_pipeline(model: str):
    """A transformers text-classification pipeline on the CPU, and its tokenizer."""
    try:
        from transformers import pipeline
    except ImportError as e:
        raise BackendError("the classifier backend needs the transformers package (and torch); install them "
                           "in the environment that runs the kit") from e
    pipe = pipeline("text-classification", model=model, device=-1, top_k=None)
    return pipe, pipe.tokenizer


class ClassifierBackend:
    """complete(system, messages) classifies the last user message; the system prompt is not used."""

    def __init__(self, cfg: RoleConfig, timeout_s: float, loader=None):
        self.model = cfg.require_model()
        self.labels = parse_labels(cfg.labels)
        self.loader = loader
        self.pipe = self.tokenizer = None
        self.lock = threading.Lock()          # one classification at a time: the timing stays a per-message CPU time

    def complete(self, system: str, messages: list) -> Reply:
        text = messages[-1]["content"] if messages else ""
        with self.lock:
            if self.pipe is None:
                self.pipe, self.tokenizer = (self.loader or hf_pipeline)(self.model)
            t0 = time.monotonic()
            scores = self.pipe(text, truncation=True)
            seconds = time.monotonic() - t0
            tokens = len(self.tokenizer(text, truncation=True)["input_ids"]) if self.tokenizer else None
        if scores and isinstance(scores[0], list):          # some versions wrap a single input in a list
            scores = scores[0]
        if not scores:
            raise BackendError("the classifier gave no scores")
        best = max(scores, key=lambda s: s["score"])
        word = self.labels.get(best["label"], best["label"])
        answer = {"label": word, "confidence": round(float(best["score"]), 4),
                  "scores": {self.labels.get(s["label"], s["label"]): round(float(s["score"]), 4) for s in scores}}
        return Reply(text=json.dumps(answer), tokens_in=tokens, tokens_out=0, cost_usd=0.0, provider="local-cpu",
                     region="local", seconds=round(seconds, 4), raw_model=self.model)

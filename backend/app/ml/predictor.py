"""Predict using an exported scikit-learn linear model without loading pickles."""
import json
import math
from functools import lru_cache
from pathlib import Path
from app.ml.features import features

MODEL_PATH = Path(__file__).resolve().parents[2] / "artifacts" / "it_v3" / "model.json"


@lru_cache(maxsize=1)
def load_model():
    return json.loads(MODEL_PATH.read_text(encoding="utf-8"))


def probabilities(text, model):
    logits = model["intercept"].copy()
    for name, counts in features(text).items():
        group = model[name]
        known = [(group["vocab"][key], count) for key, count in counts.items() if key in group["vocab"]]
        values = [(i, (1 + math.log(count)) * group["idf"][i]) for i, count in known]
        norm = math.sqrt(sum(x*x for _, x in values)) or 1
        for k, row in enumerate(group["coef"]):
            logits[k] += group["weight"] * sum(row[i]*x for i, x in values) / norm
    peak = max(logits)
    raw = [math.exp(x-peak) for x in logits]
    return [v / sum(raw) for v in raw]


def predict_intent(user_input: str):
    text = user_input.strip()
    if len(text) < 3 or len(text) > 500:
        raise ValueError("Enter an objective of 3 to 500 characters.")
    model = load_model()
    ranked = sorted(zip(model["classes"], probabilities(text, model)), key=lambda pair: -pair[1])
    label, score = ranked[0]
    uncertain = score < model["threshold"] or score - ranked[1][1] < model["margin"]
    return {
        "input": text, "predicted_intent": label, "confidence": round(score, 4),
        "requires_clarification": uncertain, "model_version": model["version"],
        "alternatives": [{"intent": name, "confidence": round(p, 4)} for name, p in ranked[:3]]
    }

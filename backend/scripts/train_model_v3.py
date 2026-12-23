"""Fit V3, export portable parameters, and evaluate both argmax and routing."""
import json
from pathlib import Path
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import sklearn
from scipy.sparse import hstack
from sklearn.feature_extraction import DictVectorizer
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay

from app.ml.features import features
from app.ml.predictor import probabilities

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "artifacts" / "it_v3"


def read_examples(name):
    pairs = []
    for line in (BASE / "data" / name).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("["):
            label = line.strip("[]")
        else:
            pairs.append((line.lower(), label))
    return pairs


def fit(training):
    examples = [features(t) for t, _ in training]
    matrices, sizes = [], []
    model = {"version": "it_v3", "threshold": 0.47, "margin": 0.15}
    for key, weight in [("word", 1.0), ("char", 0.7)]:
        vectorizer = DictVectorizer()
        counts = vectorizer.fit_transform([e[key] for e in examples])
        tfidf = TfidfTransformer(sublinear_tf=True)
        matrix = tfidf.fit_transform(counts)
        matrices.append(matrix * weight)
        sizes.append(matrix.shape[1])
        model[key] = {"weight": weight, "vocab": vectorizer.vocabulary_, "idf": tfidf.idf_.tolist()}
    x = hstack(matrices, format="csr")
    classifier = LogisticRegression(C=9.0, max_iter=1500, class_weight="balanced", random_state=42)
    classifier.fit(x, [y for _, y in training])
    model.update(classes=classifier.classes_.tolist(), intercept=classifier.intercept_.tolist())
    model["word"]["coef"] = classifier.coef_[:, :sizes[0]].tolist()
    model["char"]["coef"] = classifier.coef_[:, sizes[0]:].tolist()
    check = [probabilities(t, model) for t, _ in training]
    np.testing.assert_allclose(check, classifier.predict_proba(x), atol=1e-10)
    return model


def evaluate(model, pairs):
    true, pred, records = [], [], []
    for text, actual in pairs:
        proba = probabilities(text, model)
        best, second = sorted(proba, reverse=True)[:2]
        label = model["classes"][proba.index(best)]
        ask = best < model["threshold"] or best - second < model["margin"]
        records.append({"text": text, "actual": actual, "prediction": label,
                        "confidence": round(best, 4), "clarify": ask})
        if actual != "UNSUPPORTED":
            true.append(actual)
            pred.append(label)
    report = classification_report(true, pred, labels=model["classes"], output_dict=True, zero_division=0)
    accepted = [r for r in records if not r["clarify"] and r["actual"] != "UNSUPPORTED"]
    other = [r for r in records if r["actual"] == "UNSUPPORTED"]
    return {"test_size": len(true), "test_accuracy": report["accuracy"],
            "test_macro_f1": report["macro avg"]["f1-score"], "classification_report": report,
            "auto_routed": len(accepted), "correct_auto_routed": sum(r["prediction"] == r["actual"] for r in accepted),
            "unsupported": len(other), "unsupported_clarified": sum(r["clarify"] for r in other),
            "confusion_matrix": confusion_matrix(true, pred, labels=model["classes"]).tolist()}, records


def main():
    training = read_examples("v3_training.txt")
    test = read_examples("v3_challenge.txt")
    def signatures(pairs):
        return {tuple(sorted(features(t)["word"].items())) for t, _ in pairs}

    overlap = signatures(training) & signatures(test)
    if overlap:
        raise ValueError(f"Shared training and evaluation vectors: {overlap}")
    model = fit(training)
    result, examples = evaluate(model, test)
    result.update(model_version=model["version"], selected_model="Word and character TF-IDF logistic regression",
                  sklearn=sklearn.__version__, training_size=len(training),
                  training_by_intent=dict(Counter(y for _, y in training)), labels=model["classes"])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "model.json").write_text(json.dumps(model, separators=(",", ":")), encoding="utf-8")
    (OUT / "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    (OUT / "challenge_results.json").write_text(json.dumps(examples, indent=2), encoding="utf-8")
    fig, ax = plt.subplots(figsize=(12, 10))
    ConfusionMatrixDisplay(np.array(result["confusion_matrix"]), display_labels=model["classes"]).plot(
        cmap="Blues", xticks_rotation=38, ax=ax, values_format="d", colorbar=False)
    ax.set_title("MorphIQ IT Operations · Handwritten evaluation")
    fig.tight_layout()
    fig.savefig(OUT / "confusion_matrix.png", dpi=140)
    plt.close(fig)
    print("Training examples:", len(training))
    print("Evaluation:", result["test_size"], "Accuracy:", result["test_accuracy"])


if __name__ == "__main__":
    main()

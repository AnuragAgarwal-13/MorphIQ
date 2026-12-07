from pathlib import Path
from functools import lru_cache

import joblib


BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    BASE_DIR
    / "artifacts"
    / "v2"
    / "intent_model.joblib"
)

CONFIDENCE_THRESHOLD = 0.60
MARGIN_THRESHOLD = 0.15


@lru_cache(maxsize=1)
def load_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Trained intent model not found. "
            "Run the training script first."
        )

    return joblib.load(MODEL_PATH)


def predict_intent(user_input: str):

    user_input = user_input.strip()

    if not user_input:
        raise ValueError("User input cannot be empty")

    model = load_model()

    probabilities = model.predict_proba(
        [user_input]
    )[0]

    classes = model.classes_

    ranked_predictions = sorted(
        zip(classes, probabilities),
        key=lambda item: item[1],
        reverse=True
    )

    predicted_intent = str(
        ranked_predictions[0][0]
    )

    confidence = float(
        ranked_predictions[0][1]
    )

    second_confidence = float(
        ranked_predictions[1][1]
    )

    margin = confidence - second_confidence

    requires_clarification = (
        confidence < CONFIDENCE_THRESHOLD
        or margin < MARGIN_THRESHOLD
    )

    return {
        "input": user_input,

        "predicted_intent": predicted_intent,

        "confidence": round(confidence, 4),

        "requires_clarification":
            requires_clarification,

        "alternatives": [
            {
                "intent": str(intent),
                "confidence": round(float(score), 4)
            }
            for intent, score
            in ranked_predictions[:3]
        ],

        "model_version": "v2"
    }


if __name__ == "__main__":

    examples = [
        "Why are payments failing today?",
        "Show monthly revenue growth",
        "Find suspicious transactions",
        "Who are our top customers?",
        "Prepare a financial report",
        "Show my dashboard",
        "What is the weather today?"
    ]

    for example in examples:

        result = predict_intent(example)

        print("\nInput:", example)
        print("Intent:", result["predicted_intent"])
        print("Confidence:", result["confidence"])

        print(
            "Clarification:",
            result["requires_clarification"]
        )
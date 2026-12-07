from app.services.component_registry import (
    COMPONENT_REGISTRY,
    INTENTS
)


def score_components(
    intent: str,
    device_type: str = "desktop",
    urgency: str = "normal",
    preferences: dict | None = None
):

    if intent not in INTENTS:
        raise ValueError("Unsupported intent")

    preferences = preferences or {}

    ranked_components = []

    for component in COMPONENT_REGISTRY:

        base_score = component["relevance"].get(
            intent, 0
        )

        preference_score = float(
            preferences.get(component["id"], 0)
        )

        preference_score = max(
            -20, min(20, preference_score)
        )

        device_score = 0

        if device_type == "mobile":

            if component["type"] == "metrics":
                device_score = 10

            elif component["type"] == "table":
                device_score = -10

        urgency_score = 0

        if urgency == "high":

            if base_score >= 90:
                urgency_score = 10

            elif base_score < 60:
                urgency_score = -15

        final_score = (
            base_score
            + preference_score
            + device_score
            + urgency_score
        )

        final_score = max(
            0, min(100, final_score)
        )

        ranked_components.append({
            "id": component["id"],
            "title": component["title"],
            "type": component["type"],
            "data_source": component["data_source"],
            "size": component["size"],
            "score": round(final_score, 2)
        })

    ranked_components.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return ranked_components


if __name__ == "__main__":

    results = score_components(
        intent="PAYMENT_FAILURE",
        device_type="desktop",
        urgency="normal"
    )

    for component in results:
        print(
            component["title"],
            "=>",
            component["score"]
        )
import json
from math import isfinite
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.feedback import FeedbackRequest
from app.services.component_registry import COMPONENT_REGISTRY

MIN_WEIGHT, MAX_WEIGHT = -20.0, 20.0
FEEDBACK_ADJUSTMENTS = {"LIKE": 5.0, "DISLIKE": -5.0, "PIN": MAX_WEIGHT, "HIDE": MIN_WEIGHT}
VALID_COMPONENTS = {item["id"] for item in COMPONENT_REGISTRY}


def parse_weights(value) -> dict[str, float]:
    weights = json.loads(value) if isinstance(value, str) else value
    if not isinstance(weights, dict):
        return {}
    return {key: max(MIN_WEIGHT, min(MAX_WEIGHT, float(weight)))
            for key, weight in weights.items() if key in VALID_COMPONENTS
            and isinstance(weight, (int, float)) and isfinite(weight)}


def get_component_weights(db: Session, user_key: str) -> dict[str, float]:
    weights = db.execute(text("SELECT component_weights FROM user_preferences WHERE user_key=:user"),
                         {"user": user_key}).scalar_one_or_none()
    return parse_weights(weights)


def save_feedback(db: Session, request: FeedbackRequest, user_key: str):
    component = request.component_id
    if component not in VALID_COMPONENTS:
        raise ValueError("Invalid component ID.")
    params = {"history": request.intent_history_id, "component": component,
              "user": user_key, "kind": request.feedback_type}
    postgres = db.get_bind().dialect.name == "postgresql"
    # Serialize writes before checking for duplicates or reading old weights.
    try:
        if not postgres:
            db.execute(text("BEGIN IMMEDIATE"))
        lock = " FOR UPDATE" if postgres else ""
        row = db.execute(text("SELECT component_weights FROM user_preferences WHERE user_key=:user" + lock),
                         params).mappings().first()
        if row is None:
            raise ValueError("User preferences not found.")
        history = db.execute(text("""
            SELECT visible_components FROM intent_history WHERE id=:history AND user_key=:user
        """), params).mappings().first()
        if history is None:
            raise ValueError("Workspace history not found.")
        visible = history["visible_components"]
        if isinstance(visible, str):
            visible = json.loads(visible)
        if not visible or component not in visible:
            raise ValueError("Select a component in a newly generated workspace.")
        if db.execute(text("""
            SELECT id FROM layout_feedback WHERE intent_history_id=:history AND component_id=:component
        """), params).first():
            raise ValueError("Feedback already submitted for this component.")

        weights = parse_weights(row["component_weights"])
        previous = weights.get(component, 0.0)
        adjustment = FEEDBACK_ADJUSTMENTS[request.feedback_type]
        updated = adjustment if request.feedback_type in ("PIN", "HIDE") else previous + adjustment
        weights[component] = max(MIN_WEIGHT, min(MAX_WEIGHT, updated))
        feedback_id = db.execute(text("""
            INSERT INTO layout_feedback (intent_history_id, component_id, feedback_type)
            VALUES (:history, :component, :kind) RETURNING id
        """), params).scalar_one()
        expr = "CAST(:weights AS JSONB)" if postgres else ":weights"
        db.execute(text(f"""
            UPDATE user_preferences SET component_weights={expr}, updated_at=CURRENT_TIMESTAMP
            WHERE user_key=:user
        """), {"user": user_key, "weights": json.dumps(weights)})
        db.commit()
        return {"status": "success", "feedback_id": feedback_id, "component_id": component,
                "feedback_type": request.feedback_type, "previous_weight": previous,
                "updated_weight": weights[component], "message": "Feedback saved successfully."}
    except Exception:
        db.rollback()
        raise


def reset_component_weights(db: Session, user_key: str):
    result = db.execute(text("""
        UPDATE user_preferences SET component_weights='{}', updated_at=CURRENT_TIMESTAMP
        WHERE user_key=:user
    """), {"user": user_key})
    if not result.rowcount:
        raise ValueError("User preferences not found.")
    db.commit()
    return {"status": "success", "message": "Component preferences reset successfully."}

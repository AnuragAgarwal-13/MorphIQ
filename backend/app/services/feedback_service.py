import json

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.feedback import FeedbackRequest


MIN_WEIGHT = -20.0
MAX_WEIGHT = 20.0

FEEDBACK_ADJUSTMENTS = {
    "LIKE": 5.0,
    "DISLIKE": -5.0,
    "PIN": 20.0,
    "HIDE": -20.0,
}


VALID_COMPONENTS = {
    "overview_metrics",
    "revenue_chart",
    "failure_distribution",
    "root_cause_analysis",
    "risk_transactions",
    "recent_transactions",
    "top_customers",
    "customer_details",
    "report_export",
}


def get_component_weights(
    db: Session,
    user_key: str
) -> dict[str, float]:

    result = db.execute(
        text("""
            SELECT component_weights
            FROM user_preferences
            WHERE user_key = :user_key
        """),
        {"user_key": user_key}
    ).scalar_one_or_none()

    if not result:
        return {}

    return {
        key: float(value)
        for key, value in result.items()
        if key in VALID_COMPONENTS
        and isinstance(value, (int, float))
    }


def save_feedback(
    db: Session,
    request: FeedbackRequest,
    user_key: str
):

    if request.component_id not in VALID_COMPONENTS:
        raise ValueError("Invalid component ID.")

    try:

        history = db.execute(
            text("""
                SELECT id
                FROM intent_history
                WHERE id = :history_id
                AND user_key = :user_key
            """),
            {
                "history_id": request.intent_history_id,
                "user_key": user_key
            }
        ).scalar_one_or_none()

        if history is None:
            raise ValueError("Workspace history not found.")


        # Lock preferences during the update

        preferences = db.execute(
            text("""
                SELECT component_weights
                FROM user_preferences
                WHERE user_key = :user_key
                FOR UPDATE
            """),
            {"user_key": user_key}
        ).mappings().one_or_none()

        if preferences is None:
            raise ValueError("User preferences not found.")


        # Prevent repeated votes for the same
        # component in the same generated workspace

        existing_feedback = db.execute(
            text("""
                SELECT id
                FROM layout_feedback
                WHERE intent_history_id = :history_id
                AND component_id = :component_id
            """),
            {
                "history_id": request.intent_history_id,
                "component_id": request.component_id
            }
        ).first()

        if existing_feedback:
            raise ValueError(
                "Feedback already submitted for this component."
            )


        weights = dict(
            preferences["component_weights"] or {}
        )

        previous_weight = float(
            weights.get(request.component_id, 0.0)
        )


        # Calculate the new preference

        if request.feedback_type == "PIN":

            updated_weight = MAX_WEIGHT

        elif request.feedback_type == "HIDE":

            updated_weight = MIN_WEIGHT

        else:

            updated_weight = (
                previous_weight
                + FEEDBACK_ADJUSTMENTS[request.feedback_type]
            )

        updated_weight = max(
            MIN_WEIGHT,
            min(MAX_WEIGHT, updated_weight)
        )

        weights[request.component_id] = updated_weight


        # Store feedback history

        feedback_id = db.execute(
            text("""
                INSERT INTO layout_feedback (
                    intent_history_id,
                    component_id,
                    feedback_type
                )
                VALUES (
                    :history_id,
                    :component_id,
                    :feedback_type
                )
                RETURNING id
            """),
            {
                "history_id": request.intent_history_id,
                "component_id": request.component_id,
                "feedback_type": request.feedback_type
            }
        ).scalar_one()


        # Persist updated component preferences

        db.execute(
            text("""
                UPDATE user_preferences
                SET
                    component_weights =
                        CAST(:weights AS JSONB),
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_key = :user_key
            """),
            {
                "weights": json.dumps(weights),
                "user_key": user_key
            }
        )

        db.commit()


        return {
            "status": "success",
            "feedback_id": feedback_id,
            "component_id": request.component_id,
            "feedback_type": request.feedback_type,
            "previous_weight": previous_weight,
            "updated_weight": updated_weight,
            "message": "Feedback saved successfully."
        }

    except Exception:

        db.rollback()
        raise


def reset_component_weights(
    db: Session,
    user_key: str
):

    try:

        result = db.execute(
            text("""
                UPDATE user_preferences
                SET
                    component_weights = '{}'::jsonb,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_key = :user_key
            """),
            {"user_key": user_key}
        )

        if result.rowcount == 0:
            raise ValueError("User preferences not found.")

        db.commit()

        return {
            "status": "success",
            "message": "Component preferences reset successfully."
        }

    except Exception:

        db.rollback()
        raise
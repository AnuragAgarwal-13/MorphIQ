from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.ml.predictor import predict_intent
from app.schemas.workspace import WorkspaceRequest
from app.services.layout_engine import generate_layout


router = APIRouter(
    prefix="/api/v1/workspace",
    tags=["Adaptive Workspace"]
)


@router.post("/generate")
def create_workspace(
    request: WorkspaceRequest,
    db: Session = Depends(get_db)
):

    # Step 1: Predict user intent

    try:
        prediction = predict_intent(request.text)

    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="Intent model unavailable"
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    # Step 2: Handle uncertain predictions

    if (
        prediction["requires_clarification"]
        and request.confirmed_intent is None
    ):
        return {
            "status": "clarification_required",
            "prediction": prediction,
            "layout": None
        }

    # Step 3: Resolve the final intent

    intent = (
        request.confirmed_intent
        or prediction["predicted_intent"]
    )

    # Step 4: Ensure demo user exists

    db.execute(text("""
        INSERT INTO user_preferences (user_key)
        VALUES ('demo_user')
        ON CONFLICT (user_key) DO NOTHING
    """))

    # Step 5: Retrieve user preferences

    preferences = db.execute(text("""
        SELECT
            component_weights,
            preferred_density,
            font_scale
        FROM user_preferences
        WHERE user_key = 'demo_user'
    """)).mappings().one()

    # Step 6: Generate the adaptive layout

    layout = generate_layout(
        intent=intent,
        device_type=request.device_type,
        urgency=request.urgency,
        preferences=preferences["component_weights"],
        density=preferences["preferred_density"],
        font_scale=float(preferences["font_scale"])
    )

    # Step 7: Store prediction history

    history_id = db.execute(
        text("""
            INSERT INTO intent_history (
                user_key,
                input_text,
                predicted_intent,
                confidence,
                device_type
            )
            VALUES (
                'demo_user',
                :input_text,
                :predicted_intent,
                :confidence,
                :device_type
            )
            RETURNING id
        """),
        {
            "input_text": request.text,
            "predicted_intent":
                prediction["predicted_intent"],
            "confidence": prediction["confidence"],
            "device_type": request.device_type
        }
    ).scalar_one()

    db.commit()

    # Step 8: Return the generated workspace

    return {
        "status": "success",
        "history_id": history_id,
        "prediction": prediction,
        "resolved_intent": intent,
        "layout": layout
    }
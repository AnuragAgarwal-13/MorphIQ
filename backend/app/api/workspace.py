import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import DEMO_USER
from app.core.database import get_db
from app.ml.predictor import predict_intent
from app.schemas.workspace import WorkspaceRequest
from app.services.feedback_service import parse_weights
from app.services.layout_engine import generate_layout

router = APIRouter(prefix="/api/v1/workspace", tags=["Adaptive Workspace"])


@router.post("/generate")
def create_workspace(request: WorkspaceRequest, db: Session = Depends(get_db)):
    try:
        prediction = predict_intent(request.text)
    except FileNotFoundError as error:
        raise HTTPException(503, "Intent model unavailable") from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error

    if prediction["requires_clarification"] and request.confirmed_intent is None:
        return {"status": "clarification_required", "prediction": prediction, "layout": None}

    intent = request.confirmed_intent or prediction["predicted_intent"]
    source = "manual" if request.confirmed_intent else "model"
    user = {"user_key": DEMO_USER}
    db.execute(text("""
        INSERT INTO user_preferences (user_key) VALUES (:user_key)
        ON CONFLICT (user_key) DO NOTHING
    """), user)
    preferences = db.execute(text("""
        SELECT component_weights, preferred_density, font_scale
        FROM user_preferences WHERE user_key = :user_key
    """), user).mappings().one()
    layout = generate_layout(
        intent=intent, device_type=request.device_type, urgency=request.urgency,
        preferences=parse_weights(preferences["component_weights"]),
        density=preferences["preferred_density"], font_scale=float(preferences["font_scale"])
    )

    # Keep the ML output and the user's decision independently auditable.
    visible = json.dumps([c["id"] for c in layout["components"]])
    visible_sql = "CAST(:visible AS JSONB)" if db.get_bind().dialect.name == "postgresql" else ":visible"
    history_id = db.execute(text(f"""
        INSERT INTO intent_history (user_key, input_text, predicted_intent, confidence,
           device_type, resolved_intent, selection_source, visible_components)
        VALUES (:user_key, :input, :predicted, :confidence, :device, :intent, :source, {visible_sql})
        RETURNING id
    """), {**user, "input": request.text, "predicted": prediction["predicted_intent"],
           "confidence": prediction["confidence"], "device": request.device_type,
           "intent": intent, "source": source, "visible": visible}).scalar_one()
    db.commit()
    return {"status": "success", "history_id": history_id, "prediction": prediction,
            "resolved_intent": intent, "selection_source": source, "layout": layout}

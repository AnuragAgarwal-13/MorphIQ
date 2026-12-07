from fastapi import APIRouter, HTTPException

from app.ml.predictor import predict_intent

from app.schemas.intent import (
    IntentRequest,
    IntentResponse
)


router = APIRouter(
    prefix="/api/v1/intent",
    tags=["Intent Intelligence"]
)


@router.post(
    "/predict",
    response_model=IntentResponse
)
def classify_intent(request: IntentRequest):

    try:

        return predict_intent(request.text)

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=503,
            detail="Intent model unavailable"
        )
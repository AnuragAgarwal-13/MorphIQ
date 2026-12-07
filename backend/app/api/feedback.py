from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import get_db

from app.schemas.feedback import (
    FeedbackRequest,
    FeedbackResponse,
    PreferenceResponse,
    ResetResponse,
)

from app.services.feedback_service import (
    save_feedback,
    get_component_weights,
    reset_component_weights,
)


router = APIRouter(
    prefix="/api/v1/feedback",
    tags=["Personalization and Feedback"]
)


DEFAULT_USER_KEY = "demo_user"


@router.post(
    "/submit",
    response_model=FeedbackResponse
)
def submit_feedback(
    request: FeedbackRequest,
    db: Session = Depends(get_db)
):

    try:

        return save_feedback(
            db=db,
            request=request,
            user_key=DEFAULT_USER_KEY
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except SQLAlchemyError as error:

        raise HTTPException(
            status_code=500,
            detail="Unable to save feedback."
        ) from error


@router.get(
    "/preferences",
    response_model=PreferenceResponse
)
def get_preferences(
    db: Session = Depends(get_db)
):

    try:

        weights = get_component_weights(
            db=db,
            user_key=DEFAULT_USER_KEY
        )

        return {
            "user_key": DEFAULT_USER_KEY,
            "component_weights": weights
        }

    except SQLAlchemyError as error:

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve preferences."
        ) from error


@router.post(
    "/reset",
    response_model=ResetResponse
)
def reset_preferences(
    db: Session = Depends(get_db)
):

    try:

        return reset_component_weights(
            db=db,
            user_key=DEFAULT_USER_KEY
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except SQLAlchemyError as error:

        raise HTTPException(
            status_code=500,
            detail="Unable to reset preferences."
        ) from error
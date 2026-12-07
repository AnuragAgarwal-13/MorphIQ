from typing import Literal

from pydantic import BaseModel, Field


FeedbackType = Literal[
    "LIKE",
    "DISLIKE",
    "PIN",
    "HIDE"
]


class FeedbackRequest(BaseModel):

    intent_history_id: int = Field(gt=0)

    component_id: str = Field(
        min_length=1,
        max_length=100
    )

    feedback_type: FeedbackType


class FeedbackResponse(BaseModel):

    status: Literal["success"]

    feedback_id: int

    component_id: str

    feedback_type: FeedbackType

    previous_weight: float

    updated_weight: float

    message: str


class PreferenceResponse(BaseModel):

    user_key: str

    component_weights: dict[str, float]


class ResetResponse(BaseModel):

    status: Literal["success"]

    message: str
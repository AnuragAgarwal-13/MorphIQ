from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


FeedbackType = Literal[
    "LIKE",
    "DISLIKE",
    "PIN",
    "HIDE"
]


class FeedbackRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        json_schema_extra={"examples": [{"intent_history_id": 1, "component_id": "overview_metrics", "feedback_type": "LIKE"}]},
    )

    intent_history_id: int = Field(
        gt=0, strict=True, description="Use history_id from your latest successful workspace response."
    )

    component_id: str = Field(
        min_length=1,
        max_length=100,
        description="Copy an id from layout.components in the same response."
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

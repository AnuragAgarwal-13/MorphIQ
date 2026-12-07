from pydantic import BaseModel, Field


class IntentRequest(BaseModel):

    text: str = Field(
        min_length=3,
        max_length=500
    )


class IntentAlternative(BaseModel):

    intent: str
    confidence: float


class IntentResponse(BaseModel):

    input: str
    predicted_intent: str
    confidence: float
    requires_clarification: bool
    alternatives: list[IntentAlternative]
    model_version: str
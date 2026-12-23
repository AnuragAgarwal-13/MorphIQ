from pydantic import BaseModel, ConfigDict, Field


class IntentRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        json_schema_extra={"examples": [{"text": "Find suspicious login attempts"}]},
    )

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

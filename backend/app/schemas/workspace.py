from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class WorkspaceRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        json_schema_extra={"examples": [{"text": "Show IT operations overview", "device_type": "desktop", "urgency": "normal"}]},
    )

    text: str = Field(
        min_length=3,
        max_length=500
    )

    device_type: Literal[
        "desktop",
        "tablet",
        "mobile"
    ] = "desktop"

    urgency: Literal[
        "normal",
        "high"
    ] = "normal"

    confirmed_intent: Literal[
        "GENERAL_OVERVIEW",
        "INCIDENT_ANALYSIS",
        "INFRASTRUCTURE_MONITORING",
        "TICKET_ANALYSIS",
        "SECURITY_ANALYSIS",
        "SLA_ANALYSIS",
        "ASSET_MANAGEMENT",
        "REPORT_GENERATION"
    ] | None = None

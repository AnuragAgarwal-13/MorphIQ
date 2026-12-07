from typing import Literal
from pydantic import BaseModel, Field


class WorkspaceRequest(BaseModel):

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
        "PAYMENT_FAILURE",
        "REVENUE_ANALYSIS",
        "RISK_ANALYSIS",
        "CUSTOMER_ANALYSIS",
        "REPORT_GENERATION"
    ] | None = None
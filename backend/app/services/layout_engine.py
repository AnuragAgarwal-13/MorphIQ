from app.services.scoring_engine import score_components


WORKSPACE_CONFIG = {

    "GENERAL_OVERVIEW": {
        "title": "Business Overview",
        "description": "Monitor overall business performance",
        "workflow": [
            "Overview",
            "Explore Analytics",
            "Review Transactions"
        ],
        "controls": ["date_range", "refresh"]
    },

    "PAYMENT_FAILURE": {
        "title": "Payment Investigation",
        "description": "Investigate payment failures and error patterns",
        "workflow": [
            "Failed Payments",
            "Error Analysis",
            "Review Transactions"
        ],
        "controls": ["date_range", "error_code", "refresh"]
    },

    "REVENUE_ANALYSIS": {
        "title": "Revenue Intelligence",
        "description": "Analyze revenue and financial performance",
        "workflow": [
            "Revenue Overview",
            "Trend Analysis",
            "Performance Review"
        ],
        "controls": ["date_range", "refresh"]
    },

    "RISK_ANALYSIS": {
        "title": "Risk Investigation",
        "description": "Review transactions with elevated risk scores",
        "workflow": [
            "Risk Overview",
            "Flagged Transactions",
            "Investigation"
        ],
        "controls": ["risk_threshold", "refresh"]
    },

    "CUSTOMER_ANALYSIS": {
        "title": "Customer Intelligence",
        "description": "Understand customer spending patterns",
        "workflow": [
            "Customer Overview",
            "Top Customers",
            "Spending Analysis"
        ],
        "controls": ["date_range", "refresh"]
    },

    "REPORT_GENERATION": {
        "title": "Financial Report Workspace",
        "description": "Prepare and export financial reports",
        "workflow": [
            "Select Data",
            "Preview Report",
            "Export Report"
        ],
        "controls": ["date_range", "export", "refresh"]
    }
}


def generate_layout(
    intent: str,
    device_type: str = "desktop",
    urgency: str = "normal",
    preferences: dict | None = None,
    density: str = "comfortable",
    font_scale: float = 1.0
):

    if intent not in WORKSPACE_CONFIG:
        raise ValueError("Unsupported workspace intent")

    config = WORKSPACE_CONFIG[intent]

    ranked_components = score_components(
        intent=intent,
        device_type=device_type,
        urgency=urgency,
        preferences=preferences
    )

    # Adapt component count to device and urgency

    max_components = {
        "desktop": 6,
        "tablet": 5,
        "mobile": 4
    }.get(device_type, 6)

    if urgency == "high":
        max_components = min(max_components, 3)

    # Select only relevant components

    selected = [
        component
        for component in ranked_components
        if component["score"] >= 50
    ][:max_components]

    if not selected:
        selected = ranked_components[:1]

    components = []

    for position, component in enumerate(selected):

        if device_type == "mobile":
            column_span = 12

        elif component["size"] == "full":
            column_span = 12

        else:
            column_span = 6

        components.append({
            **component,
            "position": position + 1,
            "column_span": column_span,
            "priority": (
                "primary" if position == 0
                else "secondary"
            )
        })

    # Generate navigation from selected components

    navigation = [
        {
            "label": component["title"],
            "target": component["id"]
        }
        for component in components
    ]

    visible_ids = {
        component["id"]
        for component in components
    }

    hidden_components = [
        component["id"]
        for component in ranked_components
        if component["id"] not in visible_ids
    ]

    return {
        "intent": intent,
        "title": config["title"],
        "description": config["description"],
        "device_type": device_type,
        "urgency": urgency,
        "density": (
            "compact" if urgency == "high"
            else density
        ),
        "font_scale": font_scale,
        "grid_columns": 12,
        "components": components,
        "navigation": navigation,
        "workflow": config["workflow"],
        "controls": config["controls"],
        "hidden_components": hidden_components
    }


if __name__ == "__main__":

    import json

    layout = generate_layout(
        intent="PAYMENT_FAILURE",
        device_type="desktop"
    )

    print(json.dumps(layout, indent=4))
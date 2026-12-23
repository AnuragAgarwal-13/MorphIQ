from app.services.scoring_engine import score_components

from app.services.component_registry import WORKSPACE_CONFIG, STEP_LABELS


def generate_layout(intent: str, device_type: str = "desktop", urgency: str = "normal",
                    preferences: dict | None = None, density: str = "comfortable", font_scale: float = 1.0):
    if intent not in WORKSPACE_CONFIG:
        raise ValueError("Unsupported workspace intent")
    title, description = WORKSPACE_CONFIG[intent]
    ranked = score_components(intent, device_type, urgency, preferences)
    limit = 3 if urgency == "high" else {"desktop": 6, "tablet": 5, "mobile": 4}[device_type]
    selected = [entry for entry in ranked if entry["score"] >= 50][:limit] or ranked[:1]

    # Only pair adjacent charts. Never reorder components to fill a grid gap.
    components = []
    i = 0
    while i < len(selected):
        pair = (device_type == "desktop" and i + 1 < len(selected)
                and selected[i]["size"] == selected[i+1]["size"] == "large")
        for j in range(2 if pair else 1):
            item = selected[i+j].copy()
            components.append({**item, "position": i+j+1, "column_span": 6 if pair else 12,
                               "priority": "primary" if i+j == 0 else "secondary"})
        i += 2 if pair else 1

    visible = {c["id"] for c in components}
    controls = ["refresh"]
    if intent != "ASSET_MANAGEMENT":
        controls.append("date_range")
    if "high_risk" in visible or "alert_metrics" in visible:
        controls.append("risk_threshold")
    if any(c["type"] == "line_chart" for c in components):
        controls.append("period")
    if intent == "REPORT_GENERATION":
        controls.append("export")
    return {
        "intent": intent, "title": title, "description": description,
        "device_type": device_type, "urgency": urgency,
        "density": "compact" if urgency == "high" else density, "font_scale": font_scale,
        "grid_columns": 12, "components": components, "controls": controls,
        "navigation": [{"label": c["title"], "target": c["id"]} for c in components],
        "workflow": [STEP_LABELS[c["id"]] for c in components],
        "hidden_components": [c["id"] for c in ranked if c["id"] not in visible]
    }

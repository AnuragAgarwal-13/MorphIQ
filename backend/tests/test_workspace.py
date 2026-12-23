import pytest
from sqlalchemy import text
from app.core.database import engine
from app.ml.predictor import load_model, predict_intent
from app.services.component_registry import INTENTS, COMPONENT_REGISTRY
from app.services.layout_engine import generate_layout
from app.services.feedback_service import parse_weights

EXAMPLES = [
    "Show IT operations overview", "Investigate critical incidents", "Check server performance",
    "Show pending tickets", "Find suspicious logins", "Analyze SLA breaches",
    "Show IT asset inventory", "Generate an IT report",
]
WORKSPACE = "/api/v1/workspace/generate"
FEEDBACK = "/api/v1/feedback/"


@pytest.mark.parametrize("label,objective", list(zip(INTENTS, EXAMPLES)))
def test_model_and_workspace(client, label, objective):
    prediction = client.post("/api/v1/intent/predict", json={"text": objective}).json()
    assert prediction["predicted_intent"] == label
    assert not prediction["requires_clarification"]
    assert set(load_model()["classes"]) == set(INTENTS)
    data = client.post(WORKSPACE, json={"text": objective}).json()
    assert data["status"] == "success"
    assert data["selection_source"] == "model"
    assert data["resolved_intent"] == label
    assert data["layout"]["intent"] == label
    assert data["history_id"] > 0


@pytest.mark.parametrize("label", INTENTS)
@pytest.mark.parametrize("device,limit", [("mobile", 4), ("tablet", 5), ("desktop", 6)])
@pytest.mark.parametrize("urgency", ["high", "normal"])
def test_adaptation_and_navigation(label, device, limit, urgency):
    layout = generate_layout(label, device, urgency)
    cards = layout["components"]
    assert 1 <= len(cards) <= (3 if urgency == "high" else limit)
    assert layout["density"] == ("compact" if urgency == "high" else "comfortable")
    assert [c["score"] for c in cards] == sorted([c["score"] for c in cards], reverse=True)
    assert [c["id"] for c in cards] == [item["target"] for item in layout["navigation"]]
    assert set(c["id"] for c in cards).isdisjoint(layout["hidden_components"])
    assert len(cards) + len(layout["hidden_components"]) == len(COMPONENT_REGISTRY)
    assert len(cards) == len(layout["workflow"])
    if device != "desktop":
        assert all(c["column_span"] == 12 for c in cards)
    if label == "REPORT_GENERATION":
        assert "report_export" in [c["id"] for c in cards]


def test_clarification_and_selection(client):
    original = "Help me"
    assert predict_intent(original)["requires_clarification"]
    result = client.post(WORKSPACE, json={"text": original}).json()
    assert result["status"] == "clarification_required" and result["layout"] is None
    selected = client.post(WORKSPACE, json={"text": original, "confirmed_intent": INTENTS[5]}).json()
    assert selected["selection_source"] == "manual"
    with engine.connect() as conn:
        record = conn.execute(text("SELECT predicted_intent,resolved_intent FROM intent_history WHERE id=:id"),
                              {"id": selected["history_id"]}).one()
    assert tuple(record) == (result["prediction"]["predicted_intent"], INTENTS[5])


@pytest.mark.parametrize("body", [{"text": ""}, {"text": " " * 12}, {"text": "x"*501},
                                  {"text": "tickets", "device_type": "watch"},
                                  {"text": "assets", "urgency": "invalid"},
                                  {"text": "help", "confirmed_intent": "UNKNOWN"}])
def test_invalid_workspace_data(client, body):
    assert client.post(WORKSPACE, json=body).status_code == 422


def test_feedback_persistence_and_reset(client):
    result = client.post(WORKSPACE, json={"text": EXAMPLES[0]}).json()
    component = result["layout"]["components"][1]["id"]
    vote = {"intent_history_id": result["history_id"], "component_id": component, "feedback_type": "LIKE"}
    assert client.post(FEEDBACK+"submit", json={**vote, "component_id": "inventory"}).status_code == 400
    assert client.post(FEEDBACK+"submit", json=vote).json()["updated_weight"] == 5
    assert client.post(FEEDBACK+"submit", json=vote).status_code == 400
    assert client.get(FEEDBACK+"preferences").json()["component_weights"][component] == 5
    next_layout = client.post(WORKSPACE, json={"text": EXAMPLES[0]}).json()
    assert any(c["id"] == component and c["preference_weight"] == 5 for c in next_layout["layout"]["components"])
    assert client.post(FEEDBACK+"submit", json={**vote, "intent_history_id": next_layout["history_id"],
                                               "feedback_type": "DISLIKE"}).json()["updated_weight"] == 0
    assert client.post(FEEDBACK+"reset").status_code == 200
    assert not client.get(FEEDBACK+"preferences").json()["component_weights"]


def test_weight_bounds():
    assert parse_weights({"inventory": -300, "cpu": 500, "bogus": 100}) == {"inventory": -20, "cpu": 20}

import csv
import io
import pytest
from sqlalchemy import text
from app.api.analytics import safe_cell
from app.services.component_registry import COMPONENT_REGISTRY
from app.core.database import engine
from data.snapshot import COUNTS

BASE = "/api/v1/analytics/"
SOURCES = sorted({c["data_source"] for c in COMPONENT_REGISTRY})


def test_snapshot_load_and_repeat_start(client):
    assert client.get("/health").json()["database_mode"] == "sqlite"
    with engine.connect() as conn:
        for name, count in COUNTS.items():
            assert conn.execute(text(f"SELECT COUNT(*) FROM {name}")).scalar_one() == count
        assert not conn.execute(text("PRAGMA foreign_key_check")).all()
    assert sum(COUNTS.values()) == 88750


@pytest.mark.parametrize("source", SOURCES)
def test_sources(client, source):
    response = client.get(BASE + source)
    assert response.status_code == 200, response.text
    assert response.json()
    assert client.get(BASE+source, params={"days": 1, "threshold": 95, "period": "month"}).status_code == 200


@pytest.mark.parametrize("days", [1, 7, 30, 90])
def test_rollups_and_windows(client, days):
    def query(source, **kw):
        return client.get(BASE+source, params={"days": days, **kw}).json()
    overview = query("overview")
    incidents = query("incident_metrics")
    assert overview["active_incidents"] == incidents["unresolved"]
    assert incidents["incidents"] == incidents["resolved"] + incidents["unresolved"]
    assert sum(row["value"] for row in query("incident_trend")) == incidents["incidents"]
    assert sum(row["value"] for row in query("incident_trend", period="month")) == incidents["incidents"]
    assert overview["open_tickets"] == query("ticket_metrics")["unresolved"]
    assert all(row["risk_score"] >= 95 for row in query("high_risk", threshold=95))
    assert len(query("host_health")) == 150
    sla = query("sla_metrics")
    assert sla["tickets"] == sla["met"] + sla["breaches"] + sla["in_progress"]
    assert sum(row["value"] for row in query("breaches")) == sla["breaches"]
    assert sum(row["value"] for row in query("alert_types")) == query("alert_metrics")["alerts"]


@pytest.mark.parametrize("dataset,count", [
    ("incidents", 5000), ("tickets", 15000), ("security", 3000),
    ("infrastructure", 150), ("sla", 15000), ("assets", 500),
])
def test_complete_csv(client, dataset, count):
    preview = client.get(BASE+"report", params={"dataset": dataset}).json()
    assert len(preview) == 100
    response = client.get(BASE+f"reports/{dataset}/csv")
    rows = list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"))))
    assert len(rows) == count
    assert list(rows[0]) == list(preview[0])
    first = next(iter(rows[0]))
    assert rows[0][first] == str(preview[0][first])


def test_csv_window_and_safety(client):
    filtered = client.get(BASE+"reports/tickets/csv?days=7")
    assert len(list(csv.DictReader(io.StringIO(filtered.text)))) == client.get(BASE+"ticket_metrics?days=7").json()["tickets"]
    assert safe_cell("  =SUM(1)") == "'  =SUM(1)"
    assert safe_cell("Cloud") == "Cloud"


@pytest.mark.parametrize("path", ["overview?days=0", "high_risk?threshold=101", "cpu?period=hour",
                                  "report?dataset=invalid", "reports/missing/csv"])
def test_invalid_parameters(client, path):
    assert client.get(BASE+path).status_code == 422


def test_unknown_source(client):
    assert client.get(BASE+"missing").status_code == 404

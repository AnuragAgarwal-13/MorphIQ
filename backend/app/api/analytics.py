"""Read-only IT analytics. Only the static query catalogue supplies SQL identifiers."""
from datetime import timedelta
from typing import Annotated, Literal
import csv
import io

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db
from data.snapshot import SNAPSHOT

router = APIRouter(prefix="/api/v1/analytics", tags=["IT operations"])
Database = Annotated[Session, Depends(get_db)]
Window = Annotated[int | None, Query(ge=1, le=365)]
Report = Literal["incidents", "tickets", "infrastructure", "security", "sla", "assets"]
Group = Literal["day", "month"]
Threshold = Annotated[int, Query(ge=0, le=100)]


def parameters(days, threshold=70, period="day"):
    start = SNAPSHOT.date() - timedelta(days=(days or 36500) - 1)
    return dict(start=start.isoformat(), threshold=threshold, width=7 if period == "month" else 10,
                today=SNAPSHOT.date().isoformat(), cutoff=(SNAPSHOT.date()+timedelta(days=30)).isoformat())


# Both backends use IST calendar days. PostgreSQL sessions use Asia/Kolkata.
TICKETS = """support_tickets t JOIN support_engineers e ON e.id=t.engineer_id
             JOIN sla_records l ON l.ticket_id=t.id"""
INCIDENTS = """incidents i JOIN servers s ON s.id=i.server_id
               JOIN support_engineers e ON e.id=i.engineer_id"""
ALERTS = "security_alerts a JOIN servers s ON s.id=a.server_id"
LATEST = """server_metrics m JOIN servers s ON s.id=m.server_id
            JOIN (SELECT server_id,MAX(observed_at) AS last_at FROM server_metrics GROUP BY server_id) newest
            ON newest.server_id=m.server_id AND newest.last_at=m.observed_at"""
CRITICAL = "CASE severity WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END"
COMPLIANCE = """ROUND(100.0*COUNT(*) FILTER(WHERE outcome='Met') /
                  NULLIF(COUNT(*) FILTER(WHERE outcome!='In progress'),0),1)"""
METRICS = {
    "overview": f"""SELECT
        (SELECT COUNT(*) FROM incidents WHERE created_at>=:start AND status!='Resolved') AS active_incidents,
        (SELECT COUNT(*) FROM incidents WHERE created_at>=:start AND severity='Critical' AND status!='Resolved') AS critical_open,
        (SELECT COUNT(*) FROM support_tickets WHERE created_at>=:start AND status!='Resolved') AS open_tickets,
        (SELECT COUNT(*) FROM {LATEST} WHERE m.status='Online') AS hosts_online,
        (SELECT COUNT(*) FROM security_alerts WHERE created_at>=:start AND status!='Closed') AS active_alerts,
        (SELECT {COMPLIANCE} FROM {TICKETS} WHERE t.created_at>=:start) AS sla_met_pct""",
    "incident_metrics": """SELECT COUNT(*) AS incidents, COUNT(*) FILTER(WHERE status!='Resolved') AS unresolved,
        COUNT(*) FILTER(WHERE severity='Critical' AND status!='Resolved') AS critical_open,
        COUNT(*) FILTER(WHERE status='Investigating') AS investigating,
        COUNT(*) FILTER(WHERE status='Resolved') AS resolved, ROUND(AVG(resolution_min)) AS mttr_min
        FROM incidents WHERE created_at>=:start""",
    "host_metrics": f"""SELECT COUNT(*) AS servers, COUNT(*) FILTER(WHERE m.status='Offline') AS offline,
        ROUND(AVG(cpu_pct),1) AS avg_cpu_pct, ROUND(AVG(memory_pct),1) AS avg_ram_pct,
        ROUND(AVG(disk_pct),1) AS avg_disk_pct, ROUND(AVG(latency_ms)) AS latency_ms FROM {LATEST}""",
    "ticket_metrics": """SELECT COUNT(*) AS tickets, COUNT(*) FILTER(WHERE status!='Resolved') AS unresolved,
        COUNT(*) FILTER(WHERE status='Pending') AS pending, COUNT(*) FILTER(WHERE status='Resolved') AS resolved,
        ROUND(AVG(response_min)) AS response_min, ROUND(AVG(resolution_min)) AS mttr_min
        FROM support_tickets WHERE created_at>=:start""",
    "alert_metrics": """SELECT COUNT(*) AS alerts, COUNT(*) FILTER(WHERE status!='Closed') AS active_alerts,
        COUNT(*) FILTER(WHERE event_type LIKE '%login') AS login_alerts,
        COUNT(*) FILTER(WHERE severity='Critical') AS critical,
        COUNT(*) FILTER(WHERE risk_score>=:threshold) AS high_risk,
        COUNT(*) FILTER(WHERE status='Closed') AS closed FROM security_alerts WHERE created_at>=:start""",
    "sla_metrics": f"""SELECT {COMPLIANCE} AS sla_met_pct, COUNT(*) AS tickets,
        COUNT(*) FILTER(WHERE outcome='Met') AS met, COUNT(*) FILTER(WHERE outcome='Breached') AS breaches,
        COUNT(*) FILTER(WHERE outcome='In progress') AS in_progress, ROUND(AVG(response_min)) AS response_min
        FROM {TICKETS} WHERE t.created_at>=:start""",
    "asset_metrics": """SELECT COUNT(*) AS assets, COUNT(*) FILTER(WHERE status='Active') AS active,
        COUNT(*) FILTER(WHERE status='Maintenance') AS maintenance, COUNT(*) FILTER(WHERE status='Standby') AS standby,
        COUNT(*) FILTER(WHERE coverage_end<:today) AS expired,
        COUNT(*) FILTER(WHERE coverage_end BETWEEN :today AND :cutoff) AS due_in_30_days FROM it_assets""",
}


def trend(table, column="created_at", expression="COUNT(*)", condition="1=1"):
    return f"""SELECT SUBSTR(CAST({column} AS TEXT),1,:width) AS label, {expression} AS value
               FROM {table} WHERE {column}>=:start AND {condition} GROUP BY 1 ORDER BY 1"""


def ranking(table, field, condition="created_at>=:start", expression="COUNT(*)"):
    return f"""SELECT {field} AS label, {expression} AS value FROM {table}
               WHERE {condition} GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 8"""


CHARTS = {
    "incident_trend": trend("incidents"),
    "severity": ranking("incidents", "severity"),
    "causes": ranking("incidents", "cause"),
    "services": ranking(INCIDENTS, "s.service", "i.created_at>=:start"),
    "cpu": trend("server_metrics", "observed_at", "ROUND(AVG(cpu_pct),1)", "status='Online'"),
    "resources": ranking(LATEST, "s.site", "m.status='Online'", "ROUND(AVG(memory_pct),1)"),
    "availability": trend("server_metrics", "observed_at",
                          "ROUND(100.0*COUNT(*) FILTER(WHERE status='Online')/COUNT(*),2)"),
    "ticket_trend": trend("support_tickets"),
    "queues": ranking("support_tickets", "category", "created_at>=:start AND status!='Resolved'"),
    "teams": ranking(TICKETS, "e.team", "t.created_at>=:start AND t.status!='Resolved'"),
    "alert_types": ranking("security_alerts", "event_type"),
    "alert_trend": trend("security_alerts"),
    "alert_severity": ranking("security_alerts", "severity"),
    "breaches": ranking(TICKETS, "e.team", "t.created_at>=:start AND l.outcome='Breached'"),
    "breach_trend": trend(TICKETS, "t.created_at", condition="l.outcome='Breached'"),
    "asset_types": ranking("it_assets", "category", "1=1"),
    "locations": ranking("it_assets", "site", "1=1"),
}

DETAILS = {
    "incidents": f"""SELECT i.id, i.severity, i.status, s.service, s.hostname, i.cause, e.team,
        e.name AS engineer, i.created_at, i.resolution_min FROM {INCIDENTS} WHERE i.created_at>=:start""",
    "tickets": f"""SELECT t.id, t.priority, t.status, t.category, e.team, e.name AS engineer,
        t.created_at, t.response_min, t.resolution_min FROM {TICKETS} WHERE t.created_at>=:start""",
    "infrastructure": f"""SELECT s.hostname, s.service, s.site, s.environment, m.status, m.cpu_pct, m.memory_pct,
        m.disk_pct, m.latency_ms, m.observed_at FROM {LATEST} WHERE m.observed_at>=:start""",
    "security": f"""SELECT a.id, a.event_type, a.severity, a.status, a.risk_score,
        s.hostname, s.site, a.created_at FROM {ALERTS} WHERE a.created_at>=:start""",
    "sla": f"""SELECT t.id AS ticket_id, e.team, t.priority, l.outcome, l.target_min, t.resolution_min,
        t.response_min, t.created_at FROM {TICKETS} WHERE t.created_at>=:start""",
    "assets": """SELECT asset_tag, category, site, owner_team, status, coverage_end,
        CASE WHEN coverage_end<:today THEN 'Expired' WHEN coverage_end<=:cutoff THEN 'Due soon'
        ELSE 'Covered' END AS coverage FROM it_assets WHERE 1=1""",
}
ORDER = {"assets": "coverage_end,asset_tag", "infrastructure": "s.hostname"}
TABLES = {
    "active_incidents": DETAILS["incidents"] + f" AND i.status!='Resolved' ORDER BY {CRITICAL},i.created_at DESC,i.id",
    "open_tickets": DETAILS["tickets"] + """ AND t.status!='Resolved'
        ORDER BY CASE WHEN t.status='Pending' THEN 0 ELSE 1 END,t.created_at DESC,t.id""",
    "host_health": DETAILS["infrastructure"] + " ORDER BY m.status, m.cpu_pct DESC, s.hostname",
    "high_risk": DETAILS["security"] + " AND a.risk_score>=:threshold ORDER BY a.risk_score DESC,a.created_at DESC,a.id",
    "logins": DETAILS["security"] + " AND a.event_type LIKE '%login' ORDER BY a.created_at DESC,a.id",
    "sla_details": DETAILS["sla"] + " AND l.outcome='Breached' ORDER BY t.created_at DESC,t.id",
    "team_performance": f"""SELECT e.team,COUNT(*) AS tickets,COUNT(*) FILTER(WHERE t.status='Resolved') AS resolved,
        ROUND(AVG(t.response_min)) AS response_min, ROUND(AVG(t.resolution_min)) AS mttr_min,
        {COMPLIANCE} AS sla_met_pct FROM {TICKETS} WHERE t.created_at>=:start GROUP BY e.team ORDER BY e.team""",
    "coverage": DETAILS["assets"] + " AND coverage_end<=:cutoff ORDER BY coverage_end DESC,asset_tag",
    "inventory": DETAILS["assets"] + " ORDER BY asset_tag",
}


def report_sql(dataset):
    return DETAILS[dataset] + " ORDER BY " + ORDER.get(dataset, "created_at DESC,1")


def safe_cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


@router.get("/reports/{dataset}/csv")
def export_csv(dataset: Report, db: Database, days: Window = None):
    """Export the complete filtered report. The dashboard preview only shows 100 rows."""
    def stream():
        result = db.execute(text(report_sql(dataset)), parameters(days))
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(result.keys())
        yield "\ufeff" + buf.getvalue()
        for batch in result.partitions(500):
            buf.seek(0)
            buf.truncate()
            writer.writerows([safe_cell(v) for v in row] for row in batch)
            yield buf.getvalue()
    return StreamingResponse(stream(), media_type="text/csv",
                             headers={"Content-Disposition": f'attachment; filename="MorphIQ-{dataset}.csv"'})


@router.get("/{source}")
def analytics(source: str, db: Database, days: Window = None, threshold: Threshold = 70,
              period: Group = "day", dataset: Report = "incidents"):
    """Return metrics, chart points or a bounded table from the source catalogue."""
    params = parameters(days, threshold, period)
    if source in METRICS:
        return dict(db.execute(text(METRICS[source]), params).mappings().one())
    if source == "report":
        sql = report_sql(dataset) + " LIMIT 100"
    elif source in TABLES:
        sql = TABLES[source] + (" LIMIT 500" if source in {"inventory", "host_health", "coverage"} else " LIMIT 100")
    elif source in CHARTS:
        sql = CHARTS[source]
    else:
        raise HTTPException(404, "Unknown analytics source")
    return [dict(row) for row in db.execute(text(sql), params).mappings()]

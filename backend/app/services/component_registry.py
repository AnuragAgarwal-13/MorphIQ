"""One catalogue for the workspace descriptions, navigation and relevance ranking."""
WORKSPACE_CONFIG = {
    "GENERAL_OVERVIEW": ("IT Operations Overview", "Track service health, open work and SLA compliance."),
    "INCIDENT_ANALYSIS": ("Incident Management", "Review open incidents by severity and identify recurring causes."),
    "INFRASTRUCTURE_MONITORING": ("Infrastructure Monitoring", "Compare historical readings with the latest sample per server."),
    "TICKET_ANALYSIS": ("IT Service Desk", "Review support queues, assignments and resolution times."),
    "SECURITY_ANALYSIS": ("Security Monitoring", "Inspect login activity and filter alerts by risk score."),
    "SLA_ANALYSIS": ("SLA & Performance", "Compare resolution targets by team. Compliance excludes tickets still within target."),
    "ASSET_MANAGEMENT": ("IT Asset Management", "Check the inventory, maintenance status and coverage expiry."),
    "REPORT_GENERATION": ("Operations Reports", "Choose a dataset and export all matching records as CSV."),
}
INTENTS = tuple(WORKSPACE_CONFIG)
COMPONENT_REGISTRY = []
STEP_LABELS = {}


def register(source, title, step, kind, scores, key=None):
    key = key or source
    COMPONENT_REGISTRY.append({
        "id": key, "title": title, "type": kind, "data_source": source,
        "size": "large" if kind.endswith("chart") else "full",
        "relevance": {INTENTS[index]: value for index, value in scores.items()},
    })
    STEP_LABELS[key] = step


# Index order follows WORKSPACE_CONFIG. Shared cards keep their feedback across workspaces.
register("overview", "Service health", "Overview", "metrics", {0: 99}, "overview_metrics")
register("incident_metrics", "Incident summary", "Summary", "metrics", {1: 97})
register("host_metrics", "Latest server readings", "Server health", "metrics", {2: 97})
register("ticket_metrics", "Support summary", "Summary", "metrics", {3: 97})
register("alert_metrics", "Alert summary", "Summary", "metrics", {4: 97})
register("sla_metrics", "Resolution SLA", "Compliance", "metrics", {5: 97})
register("asset_metrics", "Asset summary", "Inventory", "metrics", {6: 97})
register("incident_trend", "Incidents over time", "Incident trend", "line_chart", {0: 91, 1: 71})
register("services", "Incidents by service", "Services", "bar_chart", {0: 87, 1: 67})
register("severity", "Incidents by severity", "Severity", "bar_chart", {1: 91})
register("causes", "Most common causes", "Causes", "bar_chart", {1: 89})
register("active_incidents", "Unresolved incidents", "Open incidents", "table", {0: 82, 1: 95})
register("cpu", "Average CPU usage (%)", "CPU trend", "line_chart", {2: 91})
register("resources", "Latest memory usage by site (%)", "Memory", "bar_chart", {2: 86})
register("host_health", "Server health by host", "Host details", "table", {2: 94})
register("availability", "Online samples (%)", "Availability", "line_chart", {2: 73})
register("ticket_trend", "Tickets opened over time", "Ticket trend", "line_chart", {3: 90, 0: 69})
register("queues", "Open tickets by category", "Categories", "bar_chart", {3: 88})
register("teams", "Open tickets by team", "Teams", "bar_chart", {3: 72, 0: 67})
register("open_tickets", "Unresolved tickets · Pending first", "Queue", "table", {3: 94})
register("alert_types", "Alerts by event type", "Event types", "bar_chart", {4: 90})
register("alert_trend", "Alerts over time", "Alert trend", "line_chart", {4: 87})
register("high_risk", "Alerts at or above the risk threshold", "Risk review", "table", {4: 94})
register("logins", "Login alerts", "Logins", "table", {4: 92})
register("alert_severity", "Alerts by severity", "Severity", "bar_chart", {4: 62})
register("breaches", "SLA breaches by team", "Teams", "bar_chart", {5: 90})
register("breach_trend", "Breaches by ticket opening date", "Trend", "line_chart", {5: 88})
register("sla_details", "Breached resolution targets", "Breaches", "table", {5: 94})
register("team_performance", "Support team performance", "Performance", "table", {5: 84, 3: 80})
register("asset_types", "Inventory by type", "Types", "bar_chart", {6: 91})
register("locations", "Assets by location", "Sites", "bar_chart", {6: 89})
register("coverage", "Expired or due within 30 days", "Coverage", "table", {6: 95})
register("inventory", "Asset register", "Register", "table", {6: 84})
register("report", "Export report", "Export CSV", "report", {7: 99}, "report_export")
register("report", "Report preview · First 100 records", "Preview", "table", {7: 90}, "report_preview")

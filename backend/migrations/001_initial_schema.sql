CREATE TABLE IF NOT EXISTS support_engineers (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, team TEXT NOT NULL, site TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS servers (
    id INTEGER PRIMARY KEY, hostname TEXT UNIQUE NOT NULL, service TEXT NOT NULL,
    site TEXT NOT NULL, environment TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS it_assets (
    id INTEGER PRIMARY KEY, asset_tag TEXT UNIQUE NOT NULL, category TEXT NOT NULL,
    site TEXT NOT NULL, owner_team TEXT NOT NULL, status TEXT NOT NULL, coverage_end DATE NOT NULL,
    server_id INTEGER UNIQUE REFERENCES servers(id)
);
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY, server_id INTEGER NOT NULL REFERENCES servers(id),
    engineer_id INTEGER NOT NULL REFERENCES support_engineers(id), severity TEXT NOT NULL,
    status TEXT NOT NULL, cause TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL,
    resolution_min INTEGER CHECK(resolution_min>=0)
);
CREATE TABLE IF NOT EXISTS support_tickets (
    id INTEGER PRIMARY KEY, category TEXT NOT NULL, priority TEXT NOT NULL, status TEXT NOT NULL,
    engineer_id INTEGER NOT NULL REFERENCES support_engineers(id), created_at TIMESTAMPTZ NOT NULL,
    response_min INTEGER NOT NULL CHECK(response_min>=0), resolution_min INTEGER CHECK(resolution_min>=0)
);
CREATE TABLE IF NOT EXISTS sla_records (
    ticket_id INTEGER PRIMARY KEY REFERENCES support_tickets(id), target_min INTEGER NOT NULL CHECK(target_min>0),
    outcome TEXT NOT NULL CHECK(outcome IN ('Met','Breached','In progress'))
);
CREATE TABLE IF NOT EXISTS server_metrics (
    id INTEGER PRIMARY KEY, server_id INTEGER NOT NULL REFERENCES servers(id),
    observed_at TIMESTAMPTZ NOT NULL, status TEXT NOT NULL CHECK(status IN ('Online','Offline')),
    cpu_pct NUMERIC CHECK(cpu_pct BETWEEN 0 AND 100), memory_pct NUMERIC CHECK(memory_pct BETWEEN 0 AND 100),
    disk_pct NUMERIC CHECK(disk_pct BETWEEN 0 AND 100), latency_ms INTEGER CHECK(latency_ms>=0),
    UNIQUE (server_id, observed_at)
);
CREATE TABLE IF NOT EXISTS security_alerts (
    id INTEGER PRIMARY KEY, server_id INTEGER NOT NULL REFERENCES servers(id), event_type TEXT NOT NULL,
    severity TEXT NOT NULL, status TEXT NOT NULL, risk_score INTEGER NOT NULL CHECK(risk_score BETWEEN 0 AND 100),
    created_at TIMESTAMPTZ NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_incident_date ON incidents(created_at);
CREATE INDEX IF NOT EXISTS ix_ticket_date ON support_tickets(created_at);
CREATE INDEX IF NOT EXISTS ix_alert_date ON security_alerts(created_at);
CREATE INDEX IF NOT EXISTS ix_metric_date ON server_metrics(observed_at);
CREATE TABLE IF NOT EXISTS user_preferences (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY, user_key TEXT UNIQUE NOT NULL,
    preferred_density TEXT NOT NULL DEFAULT 'comfortable' CHECK(preferred_density IN ('compact','comfortable')),
    font_scale NUMERIC NOT NULL DEFAULT 1 CHECK(font_scale BETWEEN 1 AND 2),
    component_weights JSONB NOT NULL DEFAULT '{}', updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS intent_history (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY, user_key TEXT NOT NULL REFERENCES user_preferences(user_key),
    input_text TEXT NOT NULL, predicted_intent TEXT NOT NULL, confidence REAL NOT NULL CHECK(confidence BETWEEN 0 AND 1),
    device_type TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_intent TEXT, selection_source TEXT, visible_components JSONB
);
CREATE TABLE IF NOT EXISTS layout_feedback (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY, intent_history_id INTEGER NOT NULL REFERENCES intent_history(id) ON DELETE CASCADE,
    component_id TEXT NOT NULL, feedback_type TEXT NOT NULL CHECK(feedback_type IN ('LIKE','DISLIKE','PIN','HIDE')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(intent_history_id, component_id)
);

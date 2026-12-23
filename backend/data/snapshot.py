from datetime import datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
SNAPSHOT = datetime(2026, 12, 23, 12, 0, tzinfo=IST)
FOLDER = Path(__file__).parent / "operations"
COUNTS = {
    "support_engineers": 100, "servers": 150, "it_assets": 500, "incidents": 5000,
    "support_tickets": 15000, "sla_records": 15000, "server_metrics": 50000, "security_alerts": 3000
}

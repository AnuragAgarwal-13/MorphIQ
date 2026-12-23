"""Rebuild all eight synthetic CSVs with a fixed seed, no network or external data."""
import csv
import random
from datetime import timedelta
from data.snapshot import COUNTS, FOLDER, SNAPSHOT


def generate():
    rng = random.Random(3427)
    pick, number = rng.choice, rng.randint
    teams = ["Network", "Cloud", "Applications", "Identity", "Workplace"]
    sites = ["Bengaluru", "Mumbai", "Hyderabad", "Pune"]
    services = ["Edge gateway", "Compute", "Service portal", "Directory", "File sync"]
    severity = ["Critical", "High", "Medium", "Low"]
    times = [240, 480, 1440, 2880]
    data = {name: [] for name in COUNTS}

    def past(minutes):
        return (SNAPSHOT - timedelta(minutes=minutes)).isoformat()

    def age():
        return number(0, 89 * 1440 + 719)

    def priority():
        return rng.choices(range(4), [4, 18, 51, 27])[0]

    for i in range(1, 101):
        data["support_engineers"].append((i, f"Engineer {i:03}", teams[(i-1) % 5], pick(sites)))
    for i in range(1, 151):
        data["servers"].append((i, f"ops-{i:03}", services[(i-1) % 5], pick(sites), pick(["Prod", "Prod", "Staging"])))
    for i in range(1, 501):
        category = "Server" if i <= 150 else pick(["Laptop", "Router", "Software", "Storage", "Switch"])
        tag = f"ops-{i:03}" if i <= 150 else f"IT-{i:04}"
        site = data["servers"][i-1][3] if i <= 150 else pick(sites)
        support = number(-60, 670)
        data["it_assets"].append((i, tag, category, site, pick(teams),
                                  pick(["Active"] * 12 + ["Maintenance", "Standby"]),
                                  (SNAPSHOT.date() + timedelta(days=support)).isoformat(),
                                  i if i <= 150 else None))
    causes = [
        ["Route instability", "Link saturation", "DNS error"],
        ["Capacity limit", "Memory pressure", "Deployment error"],
        ["Request timeout", "Release regression", "Cache miss"],
        ["Expired certificate", "Directory sync", "Session timeout"],
        ["Quota exceeded", "Sync conflict", "Storage latency"],
    ]
    for i in range(1, 5001):
        server = number(1, 150)
        group = (server - 1) % 5
        p = priority()
        elapsed = age()
        duration = number(10, times[p]*2)
        resolved = duration <= elapsed and (elapsed > 10080 or rng.random() > .22)
        cause = pick(causes[group])
        data["incidents"].append((i, server, group + 1 + 5*number(0, 19), severity[p],
                                  "Resolved" if resolved else pick(["Open", "Investigating"]),
                                  cause, past(elapsed), duration if resolved else None))

    topics = ["VPN access", "Cloud workspace", "Application issue", "Account access", "Device support"]
    for i in range(1, 15001):
        group = number(0, 4)
        p = priority()
        elapsed = age()
        target = times[p]
        duration = max(1, int(target * rng.triangular(.02, 1.4, .24)))
        done = elapsed >= duration and (elapsed > 14400 or rng.random() > .12)
        response = min(elapsed, duration, number(1, 60))
        data["support_tickets"].append((i, topics[group], severity[p],
                                      "Resolved" if done else pick(["Open", "Pending", "Assigned"]),
                                      group + 1 + 5*number(0, 19), past(elapsed), response,
                                      duration if done else None))
        outcome = "Breached" if (duration if done else elapsed) > target else ("Met" if done else "In progress")
        data["sla_records"].append((i, target, outcome))
    for i in range(50000):
        sid = i % 150 + 1
        cpu = round(min(100, max(1, rng.gauss(45 + (sid % 6)*5, 16))), 1)
        ram = round(min(100, max(1, rng.gauss(57 + (sid % 4)*5, 12))), 1)
        disk = round(min(99, 25 + (sid*19 % 68) + rng.random()*7), 1)
        # Keep a final reading at snapshot time for every host.
        observed = past((i // 150) * 388)
        state = "Offline" if rng.random() < .014 else "Online"
        data["server_metrics"].append((i+1, sid, observed, state,
            cpu if state == "Online" else None, ram if state == "Online" else None,
            disk if state == "Online" else None, number(6, 120) if state == "Online" else None))
    for i in range(1, 3001):
        kind = pick(["Failed login", "Suspicious login", "Policy violation", "Access denied", "Malware alert"])
        p = priority()
        elapsed = age()
        state = "Closed" if elapsed > 10080 or rng.random() < .48 else pick(["Open", "Investigating"])
        data["security_alerts"].append((i, number(1, 150), kind, severity[p], state,
                                         number(0, 9) + (3-p)*30 + 1, past(elapsed)))
    headers = {
        "support_engineers": "id name team site", "servers": "id hostname service site environment",
        "it_assets": "id asset_tag category site owner_team status coverage_end server_id",
        "incidents": "id server_id engineer_id severity status cause created_at resolution_min",
        "support_tickets": "id category priority status engineer_id created_at response_min resolution_min",
        "sla_records": "ticket_id target_min outcome",
        "server_metrics": "id server_id observed_at status cpu_pct memory_pct disk_pct latency_ms",
        "security_alerts": "id server_id event_type severity status risk_score created_at",
    }
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, rows in data.items():
        assert len(rows) == COUNTS[name]
        with (FOLDER / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers[name].split())
            writer.writerows(rows)
    print(f"Generated {sum(COUNTS.values()):,} synthetic rows across {len(data)} CSV files.")


if __name__ == "__main__":
    generate()

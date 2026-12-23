"""Shared, deterministic feature extraction for training and portable inference."""
import re
from collections import Counter

# Treat inflections and domain synonyms consistently across small template families.
FAMILIES = {
    "incident": "incidents", "outage": "outages downtime disruption disruptions interruptions",
    "issue": "issues", "failure": "failed failures failing fail",
    "server": "servers", "host": "hosts machines machine", "memory": "ram",
    "usage": "utilization utilisation", "metric": "metrics kpis kpi indicators",
    "ticket": "tickets", "request": "requests", "engineer": "engineers",
    "queue": "queues backlog", "team": "teams", "asset": "assets", "device": "devices",
    "license": "licenses licences licence", "expiry": "expire expired expiring expires",
    "warranty": "warranties", "breach": "breaches breached", "target": "targets",
    "deadline": "deadlines", "alert": "alerts", "login": "logins", "attempt": "attempts",
    "risk": "risks risky", "unauthorized": "unauthorised", "report": "reports reporting",
    "download": "export exporting downloads", "dashboard": "dashboards", "service": "services",
    "operation": "operations operational", "system": "systems", "trend": "trends",
}
ALIASES = {word: group for group, words in FAMILIES.items() for word in words.split()}
STOP = set("a an and are as at by can check could do does find for from get give have help how i in is it last me month my of on open our please right show that the their these this to today we what when where which who why will with would you your now days week want analyze review identify".split())


def features(text):
    value = text.lower().replace("’", "'")
    tokens = [ALIASES.get(t, t) for t in re.findall("[a-z]+(?:'[a-z]+)?", value) if t not in STOP]
    words = Counter(tokens)
    words.update(f"{a} {b}" for a, b in zip(tokens, tokens[1:]))
    chars = Counter()
    for token in tokens:
        padded = f" {token} "
        for n in (3, 4, 5):
            chars.update(padded[i:i+n] for i in range(len(padded)-n+1))
    return {"word": words, "char": chars}

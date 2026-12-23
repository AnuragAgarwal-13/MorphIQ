# Synthetic IT dataset

All records are generated from a fixed seed. The reference time is 23 December 2026, 12:00 IST. No live monitoring or personal data is required. All eight CSV files are included under `backend/data/operations`.

| Table | Rows | Key and relationship |
|---|---:|---|
| support_engineers | 100 | Engineer ID and team |
| servers | 150 | Host ID, service, environment and site |
| it_assets | 500 | Asset ID, optional unique server ID |
| incidents | 5,000 | Incident ID, host and assigned engineer |
| support_tickets | 15,000 | Ticket ID and assigned engineer |
| sla_records | 15,000 | One resolution target and outcome per ticket |
| server_metrics | 50,000 | Reading ID, host and sample timestamp |
| security_alerts | 3,000 | Alert ID and host |
| **Total** | **88,750** | Excludes preferences, history and feedback |

## How to read the dashboard

- Incidents and tickets count as open until resolved. Open includes investigating, assigned or pending work. Critical open counts unresolved critical incidents. Mean resolution time uses resolved rows only.
- Date filters select records by opening or observation date. They describe the current state of that cohort. The final calendar day is partial. Charts show days or months with matching records.
- A ticket that exceeds its resolution target is breached, including overdue open tickets. SLA compliance equals 100 × met ÷ (met + breached). Tickets still within target and unresolved are excluded. Priority targets run from four hours to two days.
- The server summary uses each host's most recent reading. The CPU trend averages available readings. Online samples measure the percentage of readings marked online. They are a proxy for availability. Offline readings have missing resource values.
- Security scores range from 1 to 100. A threshold affects the high-risk count and detail table. Other charts describe all alerts in the window. Login alerts include both failed and suspicious login events.
- Asset coverage means warranty or licence coverage. The register shows all assets. The coverage table includes expired items and those expiring in the next 30 days.
- The busiest categories chart displays up to eight entries. Most detail cards show up to 100 records with ten per page. Asset and latest host tables can show the full inventory. The Reports download includes all rows for the chosen report and time window.

## Reproduce the data

Run `python -m scripts.generate_operations` from the backend directory to rewrite the eight CSVs in a working copy. The generator uses the Python standard library. Restarting the app preserves a populated database. Use a new demo folder to load regenerated CSVs. The app imports all eight files together and checks the expected headers and row counts before committing.

# MorphIQ · Adaptive IT Operations

Anurag Agarwal · WebMorph Challenge

Type an objective such as **Investigate critical incidents**. MorphIQ predicts the task, selects relevant cards and rearranges the workspace to suit the device, urgency and saved preferences. This edition uses 88,750 synthetic IT records, with a snapshot dated 23 December 2026 at noon IST.

## Quick start on Windows

1. Extract the entire ZIP into a short writable path such as `C:\Projects`. In VS Code, open the folder containing **start.py**, **backend** and **frontend**.
2. Use Python 3.11–3.14 and Node.js 22.13 or newer with npm. Python 3.12 and Node.js 24 are the tested combination on Linux. Check with `python --version`, `node --version` and `npm --version`.
3. Open Terminal → New Terminal → Git Bash. Run the command below from the folder containing this README.

```bash
python start.py
```

The launcher creates a private virtual environment, installs Python and npm packages, checks the included model, creates a local SQLite database and imports the CSVs. It starts FastAPI and Vite and opens the dashboard. The first installation needs internet access. Keep the terminal open. **Ctrl+C** stops both servers.

If your system uses the Windows Python launcher, use `py start.py`. No model training, API keys, website URL or manual data import is needed.

| Local service | Address |
|---|---|
| Dashboard | http://127.0.0.1:5173 |
| API reference | http://127.0.0.1:8001/docs |
| Health and active database mode | http://127.0.0.1:8001/health |

## Use PostgreSQL

The launcher uses the dedicated **morphiq_it** database. Your other MorphIQ database and its preferences stay separate. SQLite and PostgreSQL maintain independent data and feedback.

1. Start PostgreSQL. In pgAdmin open the Query Tool for the maintenance database `postgres` with a role permitted to create databases. If the login role `morphiq_user` exists, run this statement once. Skip this step if the dedicated database already exists.

```sql
CREATE DATABASE morphiq_it OWNER morphiq_user;
```

2. From the project folder, run the next command. Defaults are `localhost`, port `5432`, role `morphiq_user`. If prompted, enter that role's password privately. The prompt stores nothing on disk.

```bash
python start.py --postgres
```

3. For a different port, login or a terminal without a hidden password prompt, use the following Git Bash commands. Edit the host, port, username and password locally, save and rerun the PostgreSQL command. Keep the database name as `morphiq_it`. The selected role must own the application tables or have permission to create them. Keep the local .env private.

```bash
cp -n backend/.env.example backend/.env
code backend/.env
```

For a fresh PostgreSQL installation without `morphiq_user`, create that login in pgAdmin first or use your own application login as both the database owner and DB_USER. The first successful launch creates the tables and seeds an empty database automatically. Repeat launches retain data and preferences. Open the health link to confirm `database_mode` is `postgres`.

## Try these objectives

| Objective | Workspace |
|---|---|
| Show IT operations overview | Overview |
| Investigate critical incidents | Incidents |
| Check server performance | Infrastructure |
| Show pending tickets | Service desk |
| Find suspicious logins | Security |
| Analyze SLA breaches | SLA & performance |
| Show IT asset inventory | Assets |
| Generate an SLA compliance report | Reports |

The model classifies the objective into one of eight workspaces. The selected cards show defined SQL metrics. A request for critical incidents, for example, prioritizes unresolved critical cases in a broader incident view. Use the visible controls to refine results. The input supports common time phrases such as “today” and “last 7 days”. Date windows end on the snapshot date. “Today” means the latest simulated day.

- If uncertain, MorphIQ asks you to choose a workspace. You can also select any workspace directly in the sidebar.
- **Auto** adapts to the viewport. Device buttons simulate a ranking mode. **High priority** limits the layout to three cards.
- Use thumbs up or down to adjust a component by five points, within ±20. Scores are capped at 100. A vote may leave the order unchanged. Reset preferences clears the stored weights.
- The Reports workspace previews 100 records and downloads the complete filtered CSV. Assets and the latest host readings are snapshot reports. Incident, ticket, SLA and security reports support date windows.

## Project guide

The React and TypeScript client uses Zustand, Axios and Recharts. FastAPI routes the objective through the bundled TF-IDF classifier. The ranking engine scores a catalogue of 35 components. Layout and feedback history persist through SQLAlchemy. PostgreSQL uses psycopg. SQLite uses the Python standard library.

| Location | Contents |
|---|---|
| `backend/data/operations/` | Eight synthetic CSVs |
| `backend/data/v3_training.txt` and `v3_challenge.txt` | Training and evaluation examples |
| `backend/artifacts/it_v3/` | Portable trained model, metrics, predictions and confusion matrix |
| `backend/app/services/` | Component registry, ranking, layout and feedback |
| `backend/migrations/` | PostgreSQL and SQLite schema scripts |
| `backend/scripts/` | CSV generator, importer, migrations and model training |
| `frontend/src/` | Responsive dashboard, controls and renderers |
| [Data guide](docs/DATA.md) | Table relationships and metric definitions |
| [Testing guide](docs/QA.md) | Test commands, validation and model limitations |

This local application shares a single demo identity. Keep it on loopback. It has no user authentication or live server integration. Workspace prompts are recorded locally in intent_history.

## Troubleshooting

- **Cannot open start.py** — In Git Bash run `ls`. Open the inner folder containing the script if your extractor created two folders.
- **Ports 5173 or 8001 are busy** — Stop the previous project with Ctrl+C in its terminal before starting this one.
- **PostgreSQL connection failed** — Run `python start.py --check-db`. It tests the connection without applying migrations. Confirm the PostgreSQL service, database, role and password. `python start.py` always runs the SQLite demo.
- **Interrupted install** — Run `python start.py --install` to reinstall dependencies. Add `--postgres` if needed. Use `--setup-only` to prepare without starting servers or `--no-browser` to skip opening a tab.
- **VS Code import warnings** — After setup choose Python → Select Interpreter → `backend\.venv\Scripts\python.exe`.
- **Storage** — SQLite lives at `backend/.morphiq/it-demo.sqlite3`. A partially populated dataset stops the import instead of overwriting rows. Back up any local changes before using a fresh folder.

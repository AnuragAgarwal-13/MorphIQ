# MorphIQ

### AI-Powered Intent-Driven Adaptive Workspace

MorphIQ is an intelligent enterprise analytics application that dynamically transforms its user interface based on natural-language objectives, machine learning predictions, device context and task urgency.

Unlike traditional static dashboards, MorphIQ selects, prioritizes and arranges relevant interface components according to the user's intended task.

## Project Overview

MorphIQ was developed for the WebMorph Challenge to explore intelligent, context-aware and adaptive web interfaces in a financial operations environment.

The application combines natural language processing, supervised machine learning, REST APIs, relational databases and dynamic frontend rendering.

## Core Features

- Natural-language intent classification
- Dynamic workspace generation
- Context-aware component ranking
- Adaptive navigation and task-specific workflows
- Financial analytics dashboards
- Payment failure investigation
- Revenue and customer analysis
- Risk transaction investigation
- Confidence-based intent clarification
- Device layout simulation
- Urgency-based interface adaptation
- CSV report generation
- PostgreSQL-backed workspace history

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React.js, TypeScript, Vite |
| State Management | Zustand |
| Data Visualization | Recharts |
| API Communication | Axios |
| Backend | Python, FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy, Psycopg |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Model Serialization | Joblib |
| Model Evaluation | Matplotlib |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    A[User Objective] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[NLP Intent Classifier]
    D --> E[Intent and Confidence]
    E --> F[Component Scoring Engine]
    F --> G[Dynamic Layout Engine]
    G --> H[Workspace Configuration]
    H --> B
    C <--> I[(PostgreSQL)]
    B --> J[Dynamic Component Renderer]
    J --> K[Adaptive Dashboard]
```

## Supported Intents

| Intent | Workspace |
|---|---|
| GENERAL_OVERVIEW | Business Overview |
| PAYMENT_FAILURE | Payment Investigation |
| REVENUE_ANALYSIS | Revenue Analytics |
| RISK_ANALYSIS | Risk Investigation |
| CUSTOMER_ANALYSIS | Customer Analytics |
| REPORT_GENERATION | Financial Reporting |

## Example Objectives

- Show my dashboard
- Investigate failed transactions
- Show monthly revenue growth
- Find suspicious transactions
- Show our top customers
- Generate a financial report

## Machine Learning

MorphIQ uses supervised natural language classification to identify user objectives and recommend appropriate workspaces.

The ML workflow includes:

- Synthetic intent dataset generation
- Text feature extraction
- Model training and comparison
- Intent probability prediction
- Confidence-based clarification
- Confusion matrix analysis
- Model serialization and inference

### Model Evaluation

| Metric | Baseline V1 | Model V2 |
|---|---:|---:|
| Test Accuracy | 73.46% | 78.55% |
| Macro F1-Score | 70.98% | 73.71% |

The dataset contains 3,330 generated examples across six intent categories before preprocessing.

These results are based on the synthetic evaluation dataset. Independent evaluation and improved risk-intent generalization remain areas for further development.

## Database

The PostgreSQL database contains 5,000 synthetic financial transactions representing 500 customers.

Core database tables:

- transactions
- user_preferences
- intent_history
- layout_feedback

The financial dataset is synthetic and does not contain real customer financial information.

## Project Structure

```text
MorphIQ/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── ml/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── artifacts/
│   ├── data/
│   ├── migrations/
│   ├── scripts/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── engine/
│   │   ├── services/
│   │   ├── stores/
│   │   └── types/
│   ├── package.json
│   └── .env.example
├── .gitignore
└── README.md
```

## Local Setup

### Prerequisites

- Python
- Node.js and npm
- PostgreSQL
- Git

### Backend Setup

From the project root:

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

The activation command above is for Windows Git Bash.

Create the local environment configuration:

```bash
cp .env.example .env
```

Configure PostgreSQL credentials in the local `.env` file. Create the database and application database role with the required permissions.

Initialize the database:

```bash
python -m scripts.run_migration
python -m scripts.seed_database
```

Start the backend:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --loop asyncio --http h11
```

### Frontend Setup

Open another terminal:

```bash
cd frontend
npm ci
cp .env.example .env
npm run dev -- --port 5173 --strictPort
```

### Application URLs

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://127.0.0.1:8001 |
| Swagger API | http://127.0.0.1:8001/docs |
| Health Check | http://127.0.0.1:8001/health |

## API Endpoints

| Method | Endpoint |
|---|---|
| GET | /health |
| POST | /api/v1/intent/predict |
| POST | /api/v1/workspace/generate |
| GET | /api/v1/analytics/overview |
| GET | /api/v1/analytics/revenue |
| GET | /api/v1/analytics/failures |
| GET | /api/v1/analytics/risk |
| GET | /api/v1/analytics/customers |
| GET | /api/v1/analytics/transactions |

## Current Development Status

The core adaptive workspace MVP is operational.

The feedback storage service and REST API have been implemented, with integration and runtime verification in progress.

### Planned Improvements

- Persistent feedback-driven component personalization
- Automatic device detection
- Functional analytical filters
- Accessibility preferences
- Improved layout optimization
- Independent ML evaluation
- Automated integration testing

## Author

Anurag Agarwal

Computer Science and Engineering

## Project Status

Active development — WebMorph Challenge MVP.
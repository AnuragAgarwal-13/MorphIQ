# Verification and development

Run `python start.py --setup-only` from the project root first. Normal startup needs only the runtime dependencies. In Git Bash on Windows, run the following for the automated checks.

```bash
cd backend
source .venv/Scripts/activate
python -m pip install -r requirements-test.txt
python -m pytest -q
cd ../frontend
npm test
npm run lint
npm run build
```

On Linux or macOS use `source .venv/bin/activate` instead. Backend tests select a temporary SQLite database. They exercise repeated imports, referential integrity, all eight intents, layout and preference behavior, analytics, parameter validation and CSV downloads.

## Browser walkthrough

1. Check the health endpoint for the intended database mode and model `it_v3`.
2. The initial unfiltered data should show 122 open incidents, 8 critical open incidents, 290 open tickets, 148 online servers, 135 active alerts and 89.3% SLA compliance.
3. Enter “Investigate critical incidents”. Confirm severity ordering, switch to High priority and check that at most three cards remain.
4. Restore normal priority. Vote on a card. Check the updated weight and use Reset preferences. Try “help me” to exercise clarification.
5. Check the tablet and mobile modes and resize the window in Auto. Use the menu to navigate on small screens.
6. In Security, raise the risk threshold to 95. Use the date filters in Service desk. In Reports choose Assets and download the CSV. Expect 500 data rows plus the header.

## Model training and evaluation

The shipped portable model runs without scikit-learn at startup. To retrain, use the activated environment in the backend directory.

```bash
python -m pip install -r requirements-dev.txt
python -m scripts.train_model_v3
```

Training uses 232 handwritten examples and a logistic regression classifier on word and character TF-IDF features. The training script compares portable inference with scikit-learn before exporting. See [the evaluation](../backend/artifacts/it_v3/metrics.json), [example predictions](../backend/artifacts/it_v3/challenge_results.json) and [confusion matrix](../backend/artifacts/it_v3/confusion_matrix.png).

Of 48 in-scope evaluation requests, the highest scoring label was correct on 47. The app automatically routed 47 requests, including 46 correct routes, and asked for clarification on one. All ten extra out-of-scope prompts triggered clarification. These small handwritten checks cannot establish production accuracy. The model can confuse ticket and SLA objectives. Sidebar selection overrides the prediction without overwriting the original classification in history.

## Development mode

For separate hot-reload servers, stop the launcher first. From the activated backend directory run `DB_MODE=sqlite python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001`. In a second terminal from the frontend folder run `npm run dev -- --host 127.0.0.1 --port 5173 --strictPort`. Use the local Swagger page to inspect the API. The workspace endpoint takes a text objective, device type, urgency and optional confirmed intent. Only registered analytics sources and parameterized filters are used.

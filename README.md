# Machine Learning-Driven Academic Admission System with Predictive Student Profiling

An explainable, real-time admission decision-support platform: configurable eligibility, genuine ML predictions with SHAP explanations, predictive student profiles, live dashboards, merit ranking and a human document-review workflow.

## Responsible use

Predictions are advisory estimates from historical data, never guarantees of admission. ML probability is excluded from merit ranking. Final decisions require institutional rules and authorised human review.

## Stack

FastAPI + SQLAlchemy + SQLite (dev) / PostgreSQL (DSN supported) · scikit-learn / XGBoost / SHAP · React + TypeScript + Vite + Tailwind · native WebSockets.

## Quick start

```bash
# install
python -m venv venv && venv\Scripts\activate   # or source venv/bin/activate
pip install -r requirements.txt

# seed configurable programmes (idempotent)
cd backend && python -m scripts.seed

# API
uvicorn app.main:app --reload --port 8000

# UI (second terminal)
cd frontend && npm install && npm run dev
```

Register a student account at `POST /api/v1/auth/register` (self-registration is always `student`). Create staff accounts with `python -m scripts.seed --staff` and `ADMIN_USERNAME` / `ADMIN_EMAIL` / `ADMIN_PASSWORD` set in the environment.

API docs: `http://localhost:8000/docs`.

## What is implemented

- Application submission with mandatory-field validation, duplicate prevention and generated IDs (`ADM-<year>-<n>`).
- Live tracking with nine statuses, history and WebSocket notifications.
- Eligibility evaluated against configurable per-programme criteria with per-criterion explanations.
- Real predictions from the trained admission model: probability, category, held-out-RMSE 80% interval, OOD flags and model version.
- Per-prediction SHAP explanations verified by additivity against the served artifact.
- Predictive profiles: subject strengths/weaknesses, consistency, cohort percentiles and summary.
- Eligibility-gated course recommendations using real programme criteria and marks.
- Staff dashboard with database-backed counts, distributions, department breakdowns and trends.
- Configurable, auditable merit ranking with explicit tie-breakers (no ML probability).
- Honest demand forecasting with an explicit insufficient-data verdict.
- Document upload validation, hash duplicate detection and human verification workflow.
- JWT auth, role isolation, rate limiting, audit logging and safe error handling.

## Model

The served artifact is `models/reg_linear_regression.joblib` (R² 0.8212, MAE 0.0480), selected from this repository's own evaluation results. It is configurable via `ADMISSION_MODEL`. Artifacts are loaded once per process.

## Tests

```bash
cd backend && pytest -q          # 46 passing
cd frontend && npm run build     # strict TS + production bundle
```

## Documentation

See `documentation/UPGRADE/` for architecture, feature matrix, API reference, ML report, migration notes, security audit, test results, limitations and release readiness. Phase-1 findings are in `audit/IMPLEMENTATION_GAP_REPORT.md`.

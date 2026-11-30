# Architecture — Real-Time Admission Intelligence Upgrade

## System shape

```
Browser (React + TypeScript + Vite + Tailwind)
  │  REST (JWT Bearer)                     WebSocket /api/v1/ws?token=…
  ▼                                        ▼
FastAPI (app/main.py)                Native asyncio connection manager
  │                                        │  user:{id} / role:{role} channels
  ├─ API routers (app/api/v1/*) ────────────┘
  ├─ Services (app/services/*)  — workflow, eligibility, ML adapter,
  │   profiling, recommendation, merit, forecast, documents,
  │   notifications, audit, realtime
  ├─ SQLAlchemy models (app/models/*)
  └─ SQLite (dev) / PostgreSQL (production-ready DSN)

Repository-level ml/ package
  ├─ predict_regression.py — validated, cached inference + OOD + uncertainty
  ├─ explainability.py    — SHAP on the served artifact, additivity checked
  └─ train_regression.py  — reproducible training (seed 42)
models/*.joblib — trained artifacts (not modified by this upgrade)
```

## Design decisions

| Decision | Reason |
|---|---|
| Keep FastAPI + SQLAlchemy + SQLite + Vite | Existing working modules are preserved; no rebuild |
| Add a service layer | Separates workflow rules from HTTP transport, enables reuse and testing |
| Native FastAPI WebSockets | Real-time delivery without adding a broker or new dependency |
| SHAP on the exact served artifact | Previous explanations referenced a different model; now verified by additivity |
| Best validated model as default | `models/regression_results.json`: linear regression R²=0.8212 / MAE=0.0480 vs gradient boosting R²=0.7955 / MAE=0.0502; name remains configurable |
| Additive idempotent migration | Existing SQLite database keeps its student and prediction rows |
| Advisory ML, deterministic merit | Merit uses transparent configurable weights and explicitly excludes ML probability |
| Human document verification | Automatic checks cover type/size/hash only; authenticity is not claimed |

## Request flow (application submission)

1. Pydantic validates ranges and mandatory presence is checked by `eligibility.missing_fields`.
2. Duplicate check on `(user_id, program_id, academic_year)` plus a unique index.
3. Application code allocated (`ADM-<year>-<sequence>`).
4. Eligibility evaluated against programme criteria → per-criterion structured result.
5. ML prediction executed from the cached artifact → probability, category, 80% interval, SHAP contributions, model version.
6. Merit computed (academic weights only) and department ranking recalculated.
7. Status history row, audit log row, notifications and WebSocket events written.
8. Single logical commit per mutation; concurrency guarded by an optimistic `version` column and DB unique constraints.

## Real-time channels

- `user:{id}` — status changes, document review results, submission confirmation.
- `role:{role}` and `role:admin` — new applications, document uploads, dashboard refresh.

Clients reconnect with exponential backoff (1–30 s). Authentication uses the JWT in the query string because browsers cannot set headers on WebSocket handshakes; the connection is closed with code 4401 when the token is missing or invalid.

## Data sources

Every dashboard number, ranking, recommendation, profile and forecast is computed from `applications`, `programs`, `documents`, `notifications` and the reference CSV. No synthetic or hardcoded statistics remain in the UI.

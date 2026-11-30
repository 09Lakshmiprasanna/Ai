# Implementation Gap Report

Generated after full repository audit (backend, ML, DB, frontend, tests).

## Verified working (preserve)

| Area | Status | Evidence |
|---|---|---|
| JWT auth + bcrypt | Working | `app/core/security.py`, 11 passing tests |
| RBAC dependency | Partially used | `require_role` exists but no endpoint uses it |
| Regression ML artifacts | Working | `models/reg_*.joblib`, R² 0.76–0.82 |
| Model registry (load once) | Working | `app/core/model_registry.py`, lifespan load |
| Rate limiter installed | Installed, unused | `limiter` created, zero `@limiter.limit` |
| Student CRUD | Working | `app/api/v1/students.py` |
| Prediction persistence | Working | `app/models/student.py::Prediction` |
| Frontend build | Working | Vite + TS, 10 routes |

## Gaps found

### P0 — correctness / security
1. **No student data isolation.** Any authenticated user can `GET /applications` and read every applicant's record. No `user_id` owner column exists.
2. **No authorization on state changes.** Any authenticated user (including a student) can `PUT /applications/{id}/status` to `Approved`/`Rejected`.
3. **Privilege escalation at registration.** `POST /auth/register` accepts arbitrary `role` from the request body.
4. **`get_prediction()` in `predictions.py` has no route decorator** and is unreachable; the endpoint was effectively missing.
5. **ML explanations do not match the model.** `explain_prediction()` reads `models/xgboost.joblib` (a *classification* artifact) while predictions use `reg_gradient_boosting.joblib`. Explanations are therefore unrelated to the served prediction.
6. **Fabricated ML inputs.** Missing features are silently replaced with `300/100/3/3/3/7.5/0` in `applications.py`, producing a prediction from invented data.

### P1 — missing required functionality
7. No application ID generation, no mandatory-field validation, no duplicate constraint (only name equality).
8. Eligibility is a hardcoded function; not configurable, no per-criterion explanation, not recalculated on change.
9. No prediction metadata persisted (model version, timestamp, category, confidence/uncertainty, contributions).
10. No predictive student profile, no subject-wise strengths/weaknesses, no consistency metric.
11. No course recommendation engine, no program/course data model.
12. No admin dashboard statistics, no merit ranking, no demand forecasting.
13. No document upload, validation, verification workflow, or secure storage.
14. No notifications, no status-change notification.
15. No real-time channel of any kind (no WebSocket, no SSE).
16. No audit log.

### P2 — quality / reliability
17. Model artifact re-loaded from disk on every request in `predictions.py`, `student_performance.py`, `applications.py`.
18. `analytics.py` and `models.py` are unauthenticated.
20. Multi-step writes are not transactional (multiple bare `commit()` calls).
21. No rate limiting applied anywhere; `SECRET_KEY` default is a known placeholder.
22. No generic exception handler (stack traces may leak).
23. No `alembic/` despite the dependency; schema created with `create_all` only.
24. Pydantic v1-style `class Config` in three schemas.
25. `ml/explainability.py` returns global feature importance as if it were a per-instance explanation.

## Implementation approach

Extend, do not rebuild: keep the existing FastAPI + SQLAlchemy + SQLite stack, the trained artifacts, JWT auth, and the Tailwind/Vite frontend. Add a service layer, an idempotent schema migration, native FastAPI WebSockets (no new infrastructure), and real SHAP explanations for the model that actually serves predictions.

Model selection note: `models/regression_results.json` (produced by this repository's own training run) ranks `linear_regression` best (R² 0.8212, MAE 0.0480) above `gradient_boosting` (R² 0.7955, MAE 0.0502). The default model is switched to the empirically better artifact, with the name configurable and the metrics exposed.

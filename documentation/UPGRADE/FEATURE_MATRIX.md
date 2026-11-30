# Feature Implementation Matrix

| # | Requirement | Status | Implementation | Verification |
|---|---|---|---|---|
| 1 | Real-time application processing | Implemented | `services/applications.py`: mandatory field detection, eligibility, code generation, duplicate guard, status persistence | `test_workflow.py` (5 tests) |
| 2 | Live application tracking | Implemented | Status history table, WebSocket channels, notifications, frontend auto-refresh | `test_status_transitions_and_notifications`, `test_websocket_*` |
| 3 | Configurable eligibility checker | Implemented | `services/eligibility.py` + `Program` criteria editable via `/programs/{id}` | `test_eligibility_recalculates_after_academic_change` |
| 4 | Live admission probability prediction | Implemented | `ml/predict_regression.py`, `services/ml_service.py`, cached artifacts, OOD flags, RMSE-based interval, model version | `test_ml_inference.py` (9 tests) |
| 5 | Predictive student profiling | Implemented | `services/profiling.py`: strengths, weaknesses, consistency, cohort percentiles, eligibility, prediction | `test_profile_and_recommendations_use_real_data` |
| 6 | Explainable AI | Implemented | `ml/explainability.py`: SHAP on served artifact, signed contributions, additivity assertion | `test_explanation_matches_served_model_and_is_additive` |
| 7 | Course recommendation | Implemented | `services/recommendation.py`: programme criteria gate + weighted subject/academic/test match | `test_profile_and_recommendations_use_real_data` |
| 8 | Live admin dashboard | Implemented | `services/dashboard.py`, `/admin/dashboard`, role-gated, live refresh | `test_dashboard_reflects_database` |
| 9 | Dynamic merit ranking | Implemented | `services/merit.py`: configurable weights, department ranks, tie-breakers, audit history | `test_merit_ranking_transparent_and_deterministic` |
| 10 | Demand forecasting | Implemented with limits | `services/forecast.py`: OLS trend, 80% interval, insufficient-data verdict | `test_forecast_reports_insufficient_data` |
| 11 | Real-time communication | Implemented | Native WebSocket manager; reconnecting React provider | `test_websocket_*` |
| 12 | Document verification | Implemented | Type/size/magic-byte validation, SHA-256 duplicates, human review workflow, access-controlled download | `tests/test_documents.py` (3 tests) |
| 13 | Security & data integrity | Implemented | Role isolation, registration role lock, rate limits, audit log, generic error handler, parameterised ORM queries | `tests/test_security.py` (6 tests) |
| 14 | Frontend experience | Implemented | 14 routes; student and admin dashboards; detail view with prediction, SHAP, profile, eligibility, recommendations, documents, history | `npm run build` passes |
| 15 | Backend tests | Implemented | 46 pytest tests: API, workflow, security, documents, ML | 46/46 passing |
| 16 | End-to-end workflow | Verified | Registration → submission → eligibility → prediction → profile → documents → review → ranking → decision → notification | `smoke_e2e.py` + `test_status_transitions_and_notifications` |

## Not implemented (stated honestly)

- Live deployment and GitHub publication — external services/credentials not available.
- PostgreSQL migration execution — DSN support exists, but only SQLite was exercised.
- Automated browser (Playwright) tests — dependency not installed; component/API tests and production build were run instead.
- Bias/fairness audit — the historical dataset has no protected-attributes suitable for a defensible subgroup analysis.
- Authenticity verification of uploaded documents — only integrity checks are automatic; review is human.

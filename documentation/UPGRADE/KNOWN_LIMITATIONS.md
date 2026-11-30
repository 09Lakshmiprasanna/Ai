# Known Limitations & Unresolved Issues

1. **No live deployment / repository publication.** External hosting and GitHub credentials were not available. The application runs locally via uvicorn + Vite.
2. **SQLite only in verification.** PostgreSQL DSN support and dialect-specific SQL are present, but no PostgreSQL instance was configured; production hardening is pending.
3. **Rate limits are process-local.** slowapi's in-memory counters are per worker. A shared Redis-backed store is needed for multi-worker deployment.
4. **Forecast quality.** A single department with fewer than 6 monthly periods or 20 applications returns `insufficient_data` by design. Even when available, the linear trend ignores seasonality and policy changes.
5. **Bias/fairness evaluation not performed.** The Graduate Admissions dataset has no suitable protected attributes; no meaningful subgroup audit is possible from the available data. This is reported, not silently skipped.
6. **Uncertainty interval is not a calibrated probability.** It is derived from held-out RMSE; it communicates typical residual magnitude, not a guarantee of coverage for every applicant.
7. **No authenticated browser E2E suite.** Playwright is not installed; coverage comes from API-level tests, a full workflow smoke script and a clean production build.
8. **Concurrent submissions.** Duplicate protection uses a DB unique index plus optimistic versioning. SQLite serialises writes; no stress test under high concurrency was run.
9. **Multi-step writes.** A few workflows (`create`, status change) flush status history/notifications across more than one commit to allow WebSocket publishing; a crash between commits can leave a notification missing. Core application state remains consistent.
10. **Document authenticity is not verified automatically.** Only file type, size, hash uniqueness and path safety are checked; a human reviewer must inspect content.
11. **Legacy rows without owner IDs.** Pre-upgrade student and prediction rows have `user_id = NULL`; only staff can see them. Existing demo users were not modified.
12. **Frontend unit/component tests absent.** The React code is validated by strict TypeScript compilation and production build, not by a component test runner.

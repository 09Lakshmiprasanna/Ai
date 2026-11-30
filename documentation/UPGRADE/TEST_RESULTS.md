# Automated Test Results

Run date: 2026-11-30
Environment: Python 3.12 (project venv), FastAPI 0.165, SQLAlchemy 2.1, scikit-learn 1.9.1, SHAP 0.54.1

## Backend / ML

```
cd backend
..\venv\Scripts\python.exe -m pytest -q
46 passed, 1 warning in ~29s
```

The remaining warning is a Starlette/httpx deprecation notice from the test client, not a failure.

| Test module | Coverage |
|---|---|
| `test_api.py` | Health, auth, prediction persistence, models, analytics, students |
| `test_ml.py` | Dataset loading, preprocessing, leakage |
| `test_ml_inference.py` | Artifact caching, deterministic prediction, validation, OOD, SHAP additivity, model-vs-API parity, metrics |
| `test_workflow.py` | Registration role lock, validation, duplicates, isolation, eligibility recalculation, transitions, notifications, profile, recommendations, dashboard, forecast, audit, WebSocket |
| `test_documents.py` | Upload validation, magic bytes, duplicates, human review, access control, size limit |
| `test_security.py` | Auth gates, role gates, injection-shaped input, rate limiting, error handling |

## Frontend

```
cd frontend
npm run build
✓ 43 modules transformed
✓ built in ~1s (bundle 311.67 kB / 93.75 kB gzip)
```

## End-to-end smoke

`smoke_e2e.py` exercised the complete chain against the real development database:

```
CREATE 201 → ADM-2026-27-00001, status Submitted, eligibility Eligible
PROB 0.7537 (High, linear_regression@cb83ea0a1ba4), MERIT 84.17
DUP 409 · isolation OK · eligibility/profile/recommendations OK
DASHBOARD 1 · MERIT RANK 1 · FORECAST insufficient_data
student status change 403 · staff transitions 200 (Under Review → Shortlisted)
history 4 entries · notifications 3 · audit 4
document upload 201 · duplicate upload 409 · verify 200 · download 200
```

## Not run

- Browser automation (Playwright not installed).
- Load testing / concurrent submission stress test.
- PostgreSQL integration run.

These are listed as limitations, not claimed as verified.

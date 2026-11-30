# API Documentation (v1)

Base URL: `http://localhost:8000/api/v1`
Authentication: `Authorization: Bearer <access_token>` except `/auth/register`, `/auth/login`, `/health`.
Interactive schema: `/docs`.

## Auth

| Method | Path | Roles | Notes |
|---|---|---|---|
| POST | `/auth/register` | public | Creates a **student** only; 10+ chars with letter and digit; rate limited |
| POST | `/auth/login` | public | Returns token, role, username; rate limited 10/minute |
| GET | `/auth/me` | any | Current user profile |

## Applications

| Method | Path | Roles | Notes |
|---|---|---|---|
| POST | `/applications` | any authenticated | Body: applicant_name, program_id, academic scores, subject_scores, submit. 201/409/422 |
| GET | `/applications` | any | Students see only their own rows; supports `status`, `department`, `limit` |
| GET | `/applications/{id}` | owner/staff | 404 for other students |
| PUT | `/applications/{id}/academics` | owner/staff | Recalculates eligibility, prediction, merit |
| POST | `/applications/{id}/submit` | owner/staff | Draft → Submitted |
| PUT | `/applications/{id}/status` | staff | Enforces allowed transitions; writes history + notification |
| GET | `/applications/{id}/history` | owner/staff | Full status history |
| GET | `/applications/{id}/eligibility` | owner/staff | Structured per-criterion verdict |
| POST | `/applications/{id}/eligibility/recalculate` | staff | Re-evaluates configured criteria |
| GET | `/applications/{id}/prediction` | owner/staff | Probability, category, interval, SHAP contributions, model version |
| POST | `/applications/{id}/prediction/recalculate` | staff | Re-runs inference |
| GET | `/applications/{id}/profile` | owner/staff | Predictive profile |
| GET | `/applications/{id}/recommendations` | owner/staff | Eligibility-gated programme matches |
| GET | `/applications/analytics/summary` | staff | Same aggregates as dashboard |

Allowed status transitions: Draft→Submitted; Submitted→Under Review/Documents Pending/Eligible/Not Eligible/Rejected; Under Review→Documents Pending/Eligible/Not Eligible/Shortlisted/Rejected; Documents Pending→Under Review/Eligible/Rejected; Eligible→Shortlisted/Approved/Rejected; Not Eligible→Rejected; Shortlisted→Approved/Rejected. Approved/Rejected are terminal.

## Documents

| Method | Path | Roles | Notes |
|---|---|---|---|
| GET | `/applications/{id}/documents/requirements` | owner/staff | Required/missing/verified |
| GET | `/applications/{id}/documents` | owner/staff | Metadata only |
| POST | `/applications/{id}/documents` | owner/staff | multipart: `doc_type`, `file`; PDF/PNG/JPEG ≤5 MB; SHA-256 duplicate guard |
| PUT | `/applications/documents/{id}/verify` | staff | form: `decision` = Verified/Rejected, optional `notes` |
| GET | `/applications/documents/{id}/download` | owner/staff | Streams stored file; path traversal protected |

## Programs, predictions, analytics, admin

| Method | Path | Roles | Notes |
|---|---|---|---|
| GET/POST | `/programs` | any / staff | Configurable eligibility criteria |
| GET/PUT | `/programs/{id}` | any / staff | Update thresholds, subjects, seats |
| POST | `/predictions` | any | Seven required academic features; returns genuine model output + SHAP |
| GET | `/predictions`, `/predictions/{id}` | owner/staff | Persisted prediction history |
| GET | `/analytics/overview`, `/analytics/dashboard` | staff | Database-backed counts |
| GET | `/admin/dashboard` | staff | Full statistics, distribution, trends |
| GET/POST | `/admin/merit/{department}` | staff | Ranking / forced recalculation |
| GET | `/admin/merit/{department}/history` | staff | Rank-change audit history |
| GET | `/admin/forecast` | staff | Demand forecast or explicit insufficient-data verdict |
| GET | `/admin/documents?status=` | staff | Review queue |
| GET | `/admin/audit` | staff | Audit trail |
| GET | `/student-performance/predict` (POST) | any | UCI model; requires full feature set |

## Notifications & real-time

| Method | Path | Roles | Notes |
|---|---|---|---|
| GET | `/notifications?unread_only=` | any | Own notifications |
| GET | `/notifications/unread-count` | any | Badge count |
| POST | `/notifications/read-all`, `/notifications/{id}/read` | any | Own rows only |
| WS | `/api/v1/ws?token=<jwt>` | any | Receives `connected`, status, document, dashboard events |

## Models & health

`GET /models`, `GET /models/metrics`, `GET /health` require a token except health. Health reports loaded model versions and a warning when the default secret key is in use.

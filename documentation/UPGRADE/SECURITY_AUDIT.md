# Security Audit Report

## Strengthened controls

| Area | Before | After |
|---|---|---|
| Authentication | JWT present | JWT on every API route except auth/health; WebSocket handshake token validated, closed 4401 |
| Authorisation | `require_role` defined but unused | `require_staff` on all admin and review endpoints; ownership checks on every application and prediction |
| Student isolation | Any user could list all applications | Students filtered to `user_id == self.id`; other users receive 404 |
| Registration privilege escalation | Caller chose `role` | Self-registration forced to `student`; staff via explicit seed script |
| Password policy | None | 10+ chars with letters and digits; bcrypt hashing retained |
| Rate limiting | Limiter created but unused | Login 10/minute, writes 60/minute, uploads 20/minute; 429 handler |
| File upload | Absent | Extension allowlist, size limit (5 MB), magic-byte check, UUID filename, path-containment check, SHA-256 duplicate detection |
| SQL injection | ORM already in use | Parameterised ORM only; injection-shaped query values tested to return no rows |
| Error handling | Internal errors could surface | Generic handler returns `Internal server error`; details logged server-side |
| Secrets | Placeholder key accepted silently | Health endpoint emits an explicit security warning; `.env.example` documents replacement |
| Auditability | None | Audit rows for create, update, status change, merit recalculation, document upload/review, program changes |
| CORS | Broad | Explicit origin list, restricted methods and headers |

## Advisory boundaries

- ML probability is advisory and excluded from merit. Final transitions to Approved/Rejected are staff-only and audited.
- Document verification is explicitly described in the API and UI as human review; no authenticity claim is made.
- Forecasts include limitations and refuse to produce numbers when history is insufficient.

## Residual risks

1. Default `SECRET_KEY` remains in the committed `.env` for local development; deployment must replace it.
2. SQLite is development-grade. PostgreSQL needs operational hardening (TLS, backups, least-privilege role) before production.
3. Rate limits are per-process and in-memory; behind multiple workers they must be backed by a shared store.
4. Uploaded files are served through the application; a production CDN/object store with malware scanning is advisable.
5. Access tokens are long-lived (60 minutes) with no refresh/revocation list.

## Verification

`tests/test_security.py` and `tests/test_workflow.py` cover unauthenticated access, staff-only access, ownership isolation, SQL-injection-shaped input, rate limiting and non-leaking error responses. All 46 tests pass.

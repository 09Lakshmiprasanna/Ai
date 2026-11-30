# Database Changes & Migration Documentation

## Migration mechanism

`backend/app/db/migrations.py::ensure_schema()` runs at import time and in the FastAPI lifespan. It is idempotent and additive:

1. Creates only tables that do not exist (no `create_all` re-creation of indexes).
2. Adds missing columns to pre-existing tables using inspected column names.
3. Creates named indexes that are missing; unique-index failures from legacy duplicate rows are logged and skipped rather than aborting startup.

No columns, tables or rows are dropped. Existing `students` (22 rows), `predictions` (18 rows) and users were preserved during the upgrade.

## New tables

| Table | Purpose |
|---|---|
| `programs` | Configurable programme criteria, subjects, seats, department |
| `documents` | Upload metadata, hash, type, verification state and reviewer |
| `notifications` | Persistent per-user notification feed |
| `audit_logs` | Actor, action, entity, details, IP and timestamp |

## Columns added to existing tables

**applications**: `application_code` (unique), `user_id`, `program_id`, `department`, `academic_year`, `subject_scores`, `statement`, `contact_email`, `eligibility_details`, `admission_probability`, `prediction_category`, `prediction_model`, `prediction_version`, `prediction_confidence`, `prediction_contributions`, `predicted_at`, `merit_score`, `merit_rank`, `merit_explanation`, `required_documents`, `documents_verified`, `submitted_at`, `decided_at`, `decision_notes`, `version`.

**application_status_history**: `actor_role`.
**students**: `user_id` (owner).
**predictions**: `application_id`, `user_id`, `model_version`.

## Indexes

`ix_applications_application_code` (unique), `uq_application_owner_program_year` (unique on user_id, program_id, academic_year), `ix_applications_department`, `ix_applications_status`, `ix_history_application_id`, `ix_students_user_id`, `ix_predictions_application_id`, `ix_predictions_user_id`.

## Constraints and integrity

- Duplicate submissions are blocked in the service layer and by the unique index.
- Ownership is enforced by queries and by `assert_can_view`.
- `version` supports optimistic concurrency (increment on every mutation).
- Status history and audit rows are written in the same transaction as the status change.
- Document files are stored outside the database under `backend/uploads/<application_id>/`; only metadata is in `documents`.

## Seed data

`python -m scripts.seed` inserts five institutional programmes with explicit criteria (idempotent by `code`). Staff accounts are only created with `--staff` and explicit `ADMIN_USERNAME` / `ADMIN_EMAIL` / `ADMIN_PASSWORD` environment variables; no credentials are stored in source.

## Production note

PostgreSQL is supported by the DSN and dialect-specific date/period expressions, but this upgrade was verified only against SQLite. A full Alembic revision history is recommended before a PostgreSQL production rollout.

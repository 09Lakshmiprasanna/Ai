"""Idempotent, additive schema migration.

The project uses ``Base.metadata.create_all`` rather than Alembic revisions, and
ships an existing SQLite database with data. ``create_all`` never alters existing
tables, so columns added by later versions are applied here explicitly.

Only additive, backwards-compatible DDL is issued. Nothing is dropped or
rewritten, so existing student/prediction rows are preserved.
"""
from sqlalchemy import inspect, text

from app.db.database import Base, engine

# column name -> DDL type (SQLite / PostgreSQL compatible)
_ADDED_COLUMNS: dict[str, dict[str, str]] = {
    "applications": {
        "application_code": "VARCHAR",
        "user_id": "INTEGER",
        "program_id": "INTEGER",
        "department": "VARCHAR",
        "academic_year": "VARCHAR",
        "subject_scores": "TEXT",
        "statement": "TEXT",
        "contact_email": "VARCHAR",
        "eligibility_details": "TEXT",
        "admission_probability": "FLOAT",
        "prediction_category": "VARCHAR",
        "prediction_model": "VARCHAR",
        "prediction_version": "VARCHAR",
        "prediction_confidence": "FLOAT",
        "prediction_contributions": "TEXT",
        "predicted_at": "DATETIME",
        "merit_score": "FLOAT",
        "merit_rank": "INTEGER",
        "merit_explanation": "TEXT",
        "required_documents": "TEXT",
        "documents_verified": "BOOLEAN DEFAULT 0",
        "submitted_at": "DATETIME",
        "decided_at": "DATETIME",
        "decision_notes": "TEXT",
        "version": "INTEGER DEFAULT 1",
    },
    "application_status_history": {
        "actor_role": "VARCHAR",
    },
    "students": {
        "user_id": "INTEGER",
    },
    "predictions": {
        "application_id": "INTEGER",
        "user_id": "INTEGER",
        "model_version": "VARCHAR",
    },
}

_ADDED_INDEXES: list[tuple[str, str, str, bool]] = [
    # (index name, table, columns, unique)
    ("ix_applications_application_code", "applications", "application_code", True),
    ("ix_applications_user_id", "applications", "user_id", False),
    ("ix_applications_department", "applications", "department", False),
    ("ix_applications_status", "applications", "status", False),
    (
        "uq_application_owner_program_year",
        "applications",
        "user_id, program_id, academic_year",
        True,
    ),
    ("ix_history_application_id", "application_status_history", "application_id", False),
    ("ix_students_user_id", "students", "user_id", False),
    ("ix_predictions_application_id", "predictions", "application_id", False),
    ("ix_predictions_user_id", "predictions", "user_id", False),
]


def _existing_columns(conn, table: str) -> set[str]:
    return {c["name"] for c in inspect(conn).get_columns(table)}


def ensure_schema() -> list[str]:
    """Create missing tables/columns/indexes. Returns a log of applied changes."""
    import app.models  # noqa: F401  (register all tables on Base.metadata)

    applied: list[str] = []

    with engine.begin() as conn:
        existing_tables = set(inspect(conn).get_table_names())

        # 1. Create only tables that are entirely missing.
        for table in Base.metadata.sorted_tables:
            if table.name not in existing_tables:
                table.create(bind=conn)
                applied.append(f"CREATE TABLE {table.name}")

        # 2. Add missing columns to pre-existing tables.
        for table, columns in _ADDED_COLUMNS.items():
            if table not in existing_tables:
                continue
            present = _existing_columns(conn, table)
            for name, ddl in columns.items():
                if name in present:
                    continue
                conn.execute(text(f'ALTER TABLE "{table}" ADD COLUMN "{name}" {ddl}'))
                applied.append(f"ALTER TABLE {table} ADD COLUMN {name}")

        # 3. Create indexes that do not exist yet.
        for index_name, table, columns, unique in _ADDED_INDEXES:
            if table not in existing_tables:
                continue
            exists = conn.execute(
                text("SELECT 1 FROM sqlite_master WHERE type='index' AND name=:n"),
                {"n": index_name},
            ).first() if engine.dialect.name == "sqlite" else conn.execute(
                text("SELECT 1 FROM pg_indexes WHERE indexname=:n"), {"n": index_name}
            ).first()
            if exists:
                continue
            unique_sql = "UNIQUE " if unique else ""
            try:
                conn.execute(
                    text(f'CREATE {unique_sql}INDEX "{index_name}" ON "{table}" ({columns})')
                )
                applied.append(f"CREATE INDEX {index_name}")
            except Exception as exc:  # pragma: no cover - defensive
                # A unique index can fail on legacy duplicate rows; keep the app
                # usable and report instead of crashing at import time.
                applied.append(f"SKIPPED INDEX {index_name}: {exc}")

    return applied

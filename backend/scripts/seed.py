"""Seed institutional programme data (idempotent) and optional staff accounts.

Usage:
    python -m scripts.seed              # seed programmes only
    python -m scripts.seed --staff      # also create a staff account

Staff credentials are read from environment variables ADMIN_USERNAME /
ADMIN_EMAIL / ADMIN_PASSWORD; nothing is hardcoded and nothing is overwritten.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.security import hash_password
from app.db.database import SessionLocal
from app.db.migrations import ensure_schema
from app.models.program import Program
from app.models.user import User

PROGRAMS = [
    {
        "code": "MTECH-CSE",
        "name": "M.Tech Computer Science",
        "department": "Engineering & Technology",
        "min_cgpa": 8.0,
        "min_gre": 310,
        "min_toefl": 90,
        "min_sop": 3.5,
        "min_lor": 3.5,
        "require_research": False,
        "required_subjects": [{"subject": "Mathematics", "min_score": 70}],
        "preferred_subjects": [{"subject": "Mathematics", "weight": 0.6}, {"subject": "Programming", "weight": 0.4}],
        "seats": 40,
    },
    {
        "code": "MTECH-DS",
        "name": "M.Tech Data Science",
        "department": "Engineering & Technology",
        "min_cgpa": 7.5,
        "min_gre": 305,
        "min_toefl": 90,
        "min_sop": 3.0,
        "min_lor": 3.0,
        "require_research": False,
        "required_subjects": [{"subject": "Mathematics", "min_score": 65}],
        "preferred_subjects": [{"subject": "Mathematics", "weight": 0.7}, {"subject": "Statistics", "weight": 0.3}],
        "seats": 30,
    },
    {
        "code": "MBA-GEN",
        "name": "Master of Business Administration",
        "department": "Management",
        "min_cgpa": 7.0,
        "min_gre": 290,
        "min_toefl": 85,
        "min_sop": 3.0,
        "min_lor": 3.0,
        "require_research": False,
        "required_subjects": [],
        "preferred_subjects": [{"subject": "Economics", "weight": 0.5}, {"subject": "Business", "weight": 0.5}],
        "seats": 60,
    },
    {
        "code": "MSC-PHY",
        "name": "M.Sc Physics",
        "department": "Sciences",
        "min_cgpa": 7.5,
        "min_gre": 295,
        "min_toefl": 85,
        "min_sop": 3.0,
        "min_lor": 3.0,
        "require_research": True,
        "required_subjects": [{"subject": "Physics", "min_score": 70}, {"subject": "Mathematics", "min_score": 60}],
        "preferred_subjects": [{"subject": "Physics", "weight": 0.7}, {"subject": "Mathematics", "weight": 0.3}],
        "seats": 25,
    },
    {
        "code": "MSC-MATH",
        "name": "M.Sc Mathematics",
        "department": "Sciences",
        "min_cgpa": 7.0,
        "min_gre": 290,
        "min_toefl": 85,
        "min_sop": 3.0,
        "min_lor": 3.0,
        "require_research": False,
        "required_subjects": [{"subject": "Mathematics", "min_score": 70}],
        "preferred_subjects": [{"subject": "Mathematics", "weight": 1.0}],
        "seats": 25,
    },
]


def seed_programs(db) -> list[str]:
    created = []
    for data in PROGRAMS:
        if db.query(Program).filter(Program.code == data["code"]).first():
            continue
        db.add(Program(**data))
        created.append(data["code"])
    db.commit()
    return created


def seed_staff(db) -> str | None:
    username = os.getenv("ADMIN_USERNAME")
    email = os.getenv("ADMIN_EMAIL")
    password = os.getenv("ADMIN_PASSWORD")
    if not all([username, email, password]):
        print("Staff not created: set ADMIN_USERNAME, ADMIN_EMAIL and ADMIN_PASSWORD.")
        return None
    if db.query(User).filter(User.username == username).first():
        print(f"Staff account '{username}' already exists; nothing changed.")
        return None
    db.add(
        User(
            username=username,
            email=email,
            hashed_password=hash_password(password),
            role="admin",
        )
    )
    db.commit()
    return username


def main() -> None:
    ensure_schema()
    db = SessionLocal()
    try:
        created = seed_programs(db)
        print(f"Programmes created: {created or 'none (already present)'}")
        if "--staff" in sys.argv:
            print(f"Staff created: {seed_staff(db) or 'none'}")
    finally:
        db.close()


if __name__ == "__main__":
    main()

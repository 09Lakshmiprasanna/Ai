"""Course recommendations derived from programme requirements and real marks."""
from __future__ import annotations

from typing import Any

from app.models.application import Application
from app.models.program import Program
from app.services import eligibility as eligibility_service

WEIGHTS = {"subject_fit": 0.45, "academic_fit": 0.35, "test_fit": 0.20}


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))


def _score_program(application: Application, program: Program) -> dict[str, Any]:
    subject_scores = application.subject_scores or {}
    preferred = program.preferred_subjects or []
    required = program.required_subjects or []

    subject_names = [p.get("subject") for p in preferred] or [r.get("subject") for r in required]
    available = [float(subject_scores[name]) for name in subject_names if name in subject_scores]

    components: dict[str, float | None] = {
        "subject_fit": (sum(available) / len(available) / 100.0) if available else None,
        "academic_fit": None,
        "test_fit": None,
    }

    if application.cgpa is not None:
        min_cgpa = program.min_cgpa or 7.0
        headroom = max(0.1, 10.0 - min_cgpa)
        components["academic_fit"] = _clamp((float(application.cgpa) - min_cgpa) / headroom)

    if application.gre_score is not None and application.toefl_score is not None:
        components["test_fit"] = _clamp(
            0.5 * (float(application.gre_score) / 340.0) + 0.5 * (float(application.toefl_score) / 120.0)
        )

    used = {k: v for k, v in components.items() if v is not None}
    total_weight = sum(WEIGHTS[k] for k in used)
    match = (
        sum(WEIGHTS[k] * v for k, v in used.items()) / total_weight if total_weight else 0.0
    )

    return {
        "program_id": program.id,
        "code": program.code,
        "name": program.name,
        "department": program.department,
        "seats": program.seats,
        "match_score": round(match * 100, 1),
        "components": {
            k: (round(v * 100, 1) if v is not None else None) for k, v in components.items()
        },
        "weights": {k: WEIGHTS[k] for k in used},
        "note": (
            "Match combines subject fit, academic headroom above the programme minimum, "
            "and standardised test performance. It is not an admission probability."
        ),
    }


def recommend(application: Application, programs: list[Program]) -> dict[str, Any]:
    recommended: list[dict[str, Any]] = []
    ineligible: list[dict[str, Any]] = []

    for program in programs:
        if not program.is_active:
            continue
        eligibility = eligibility_service.evaluate(application, program)
        scored = _score_program(application, program)
        scored["eligibility_status"] = eligibility["status"]

        if eligibility["eligible"]:
            recommended.append(scored)
        else:
            scored["reasons"] = eligibility["failed_criteria"] or [eligibility["summary"]]
            ineligible.append(scored)

    recommended.sort(key=lambda item: item["match_score"], reverse=True)
    ineligible.sort(key=lambda item: item["match_score"], reverse=True)

    return {
        "recommended": recommended,
        "not_eligible": ineligible,
        "method": {
            "weights": WEIGHTS,
            "eligibility": "Each programme's configured criteria (see /programs).",
            "note": (
                "Only programmes whose configured eligibility criteria are met appear under "
                "'recommended'. Match scores use real subject marks and academic fields."
            ),
        },
    }

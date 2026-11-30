"""Configurable eligibility evaluation.

Criteria come from the programme record, falling back to system defaults. The
result is structured so the UI can explain every individual criterion rather
than showing a single opaque verdict.
"""
from __future__ import annotations

from typing import Any

from app.core.config import settings
from app.models.application import Application
from app.models.program import Program

# Academic fields that must be present before an eligibility verdict is meaningful.
MANDATORY_FIELDS = {
    "cgpa": "CGPA",
    "gre_score": "GRE score",
    "toefl_score": "TOEFL score",
    "university_rating": "University rating",
    "sop": "Statement of purpose rating",
    "lor": "Letter of recommendation rating",
    "research": "Research experience",
}


def missing_fields(application: Application) -> list[str]:
    return [field for field in MANDATORY_FIELDS if getattr(application, field, None) is None]


def _check(
    criterion: str,
    label: str,
    required: Any,
    actual: Any,
    passed: bool,
    explanation: str,
    required_flag: bool = True,
) -> dict[str, Any]:
    return {
        "criterion": criterion,
        "label": label,
        "threshold": required,
        "actual": actual,
        "passed": passed,
        "required": required_flag,
        "explanation": explanation,
    }


def _criteria_for(program: Program | None) -> dict[str, Any]:
    return {
        "min_cgpa": getattr(program, "min_cgpa", None) or settings.DEFAULT_MIN_CGPA,
        "min_gre": getattr(program, "min_gre", None) or settings.DEFAULT_MIN_GRE,
        "min_toefl": getattr(program, "min_toefl", None) or settings.DEFAULT_MIN_TOEFL,
        "min_sop": getattr(program, "min_sop", None),
        "min_lor": getattr(program, "min_lor", None),
        "require_research": bool(getattr(program, "require_research", False)),
        "required_subjects": getattr(program, "required_subjects", None) or [],
    }


def evaluate(application: Application, program: Program | None = None) -> dict[str, Any]:
    criteria = _criteria_for(program)
    checks: list[dict[str, Any]] = []

    absent = missing_fields(application)
    for field in absent:
        checks.append(
            _check(
                field,
                MANDATORY_FIELDS[field],
                "required",
                None,
                False,
                f"{MANDATORY_FIELDS[field]} has not been provided.",
            )
        )

    if not absent:
        cgpa = float(application.cgpa)
        checks.append(
            _check(
                "cgpa",
                "Minimum CGPA",
                criteria["min_cgpa"],
                cgpa,
                cgpa >= criteria["min_cgpa"],
                f"CGPA {cgpa:g} {'meets' if cgpa >= criteria['min_cgpa'] else 'is below'} the "
                f"required {criteria['min_cgpa']:g}.",
            )
        )

        gre = float(application.gre_score)
        checks.append(
            _check(
                "gre_score",
                "Minimum GRE score",
                criteria["min_gre"],
                gre,
                gre >= criteria["min_gre"],
                f"GRE {gre:g} {'meets' if gre >= criteria['min_gre'] else 'is below'} the "
                f"required {criteria['min_gre']:g}.",
            )
        )

        toefl = float(application.toefl_score)
        checks.append(
            _check(
                "toefl_score",
                "Minimum TOEFL score",
                criteria["min_toefl"],
                toefl,
                toefl >= criteria["min_toefl"],
                f"TOEFL {toefl:g} {'meets' if toefl >= criteria['min_toefl'] else 'is below'} the "
                f"required {criteria['min_toefl']:g}.",
            )
        )

        if criteria["min_sop"] is not None:
            sop = float(application.sop)
            checks.append(
                _check(
                    "sop",
                    "Minimum SOP rating",
                    criteria["min_sop"],
                    sop,
                    sop >= criteria["min_sop"],
                    f"SOP rating {sop:g} {'meets' if sop >= criteria['min_sop'] else 'is below'} "
                    f"the required {criteria['min_sop']:g}.",
                )
            )

        if criteria["min_lor"] is not None:
            lor = float(application.lor)
            checks.append(
                _check(
                    "lor",
                    "Minimum LOR rating",
                    criteria["min_lor"],
                    lor,
                    lor >= criteria["min_lor"],
                    f"LOR rating {lor:g} {'meets' if lor >= criteria['min_lor'] else 'is below'} "
                    f"the required {criteria['min_lor']:g}.",
                )
            )

        if criteria["require_research"]:
            research = int(application.research)
            checks.append(
                _check(
                    "research",
                    "Research experience",
                    1,
                    research,
                    research >= 1,
                    "Research experience is required for this programme."
                    if research < 1
                    else "Research experience requirement met.",
                )
            )

    subject_scores = application.subject_scores or {}
    for requirement in criteria["required_subjects"]:
        subject = requirement.get("subject")
        minimum = float(requirement.get("min_score", 0))
        actual = subject_scores.get(subject)
        checks.append(
            _check(
                f"subject:{subject}",
                f"Subject requirement: {subject}",
                minimum,
                actual,
                actual is not None and float(actual) >= minimum,
                (
                    f"{subject} score {actual:g} meets the required {minimum:g}."
                    if actual is not None and float(actual) >= minimum
                    else (
                        f"{subject} score {actual:g} is below the required {minimum:g}."
                        if actual is not None
                        else f"No {subject} score was provided; {minimum:g} is required."
                    )
                ),
            )
        )

    if absent:
        status = "Incomplete"
        summary = "Eligibility cannot be determined until all mandatory academic fields are provided."
    else:
        failed = [c for c in checks if not c["passed"]]
        status = "Not Eligible" if failed else "Eligible"
        summary = (
            f"Meets all {len(checks)} admission criteria for "
            f"{program.name if program else 'the general programme'}."
            if not failed
            else "Does not meet: " + "; ".join(c["label"] for c in failed) + "."
        )

    return {
        "status": status,
        "eligible": status == "Eligible",
        "summary": summary,
        "checks": checks,
        "failed_criteria": [c["label"] for c in checks if not c["passed"]],
        "criteria_source": f"program:{program.code}" if program else "system-defaults",
    }

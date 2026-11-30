"""Predictive student profiling built from an application's real academic data."""
from __future__ import annotations

import statistics
from typing import Any

from ml.predict_regression import FEATURE_SPEC, percentile_rank, training_distribution

from app.models.application import Application
from app.services import eligibility as eligibility_service
from app.services import ml_service

FIELD_LABELS = {
    "gre_score": "GRE score",
    "toefl_score": "TOEFL score",
    "cgpa": "CGPA",
    "sop": "Statement of purpose",
    "lor": "Letter of recommendation",
    "university_rating": "University rating",
    "research": "Research experience",
}

STRENGTH_THRESHOLD = 75.0
WEAKNESS_THRESHOLD = 60.0


def _subject_analysis(subject_scores: dict[str, float] | None) -> dict[str, Any]:
    scores = {k: float(v) for k, v in (subject_scores or {}).items() if isinstance(v, (int, float))}
    if not scores:
        return {
            "subjects": [],
            "strengths": [],
            "weaknesses": [],
            "consistency": None,
            "consistency_note": "No subject-level marks were supplied, so consistency cannot be measured.",
        }

    ordered = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    subjects = [{"subject": k, "score": round(v, 1)} for k, v in ordered]
    strengths = [s for s in subjects if s["score"] >= STRENGTH_THRESHOLD]
    weaknesses = [s for s in subjects if s["score"] < WEAKNESS_THRESHOLD]

    if len(scores) >= 3:
        values = list(scores.values())
        mean = statistics.fmean(values)
        sd = statistics.pstdev(values)
        cv = (sd / mean) if mean else 0.0
        consistency = round(max(0.0, min(1.0, 1.0 - cv)) * 100, 1)
        note = (
            f"Coefficient of variation across {len(values)} subjects is {cv:.2f}; "
            "100 means perfectly even performance."
        )
    else:
        consistency = None
        note = "At least three subject marks are needed to measure consistency."

    return {
        "subjects": subjects,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "consistency": consistency,
        "consistency_note": note,
    }


def build_profile(application: Application, program=None, include_prediction: bool = True) -> dict[str, Any]:
    distribution = training_distribution()
    percentiles: dict[str, Any] = {}
    for field in ("gre_score", "toefl_score", "cgpa"):
        value = getattr(application, field, None)
        if value is None:
            continue
        column = FEATURE_SPEC[field][0]
        percentiles[field] = {
            "value": float(value),
            "percentile": round(percentile_rank(field, float(value)) or 0.0, 1),
            "dataset_median": distribution.get(column, {}).get("median"),
            "dataset_p75": distribution.get(column, {}).get("p75"),
        }

    above_median: list[dict[str, Any]] = []
    below_median: list[dict[str, Any]] = []
    for field, info in percentiles.items():
        entry = {
            "field": field,
            "label": FIELD_LABELS[field],
            "value": info["value"],
            "percentile": info["percentile"],
            "dataset_median": info["dataset_median"],
        }
        if info["percentile"] >= 75:
            above_median.append(entry)
        elif info["percentile"] <= 25:
            below_median.append(entry)

    eligibility = eligibility_service.evaluate(application, program)
    subject = _subject_analysis(application.subject_scores)

    prediction = None
    prediction_error = None
    if include_prediction and not eligibility_service.missing_fields(application):
        try:
            prediction = ml_service.run_prediction(application)
        except Exception as exc:  # prediction is advisory; profile still renders
            prediction_error = str(exc)

    weaknesses: list[str] = []
    for label in eligibility["failed_criteria"]:
        weaknesses.append(f"Does not meet admission criterion: {label}.")
    for item in below_median:
        weaknesses.append(
            f"{item['label']} is at the {item['percentile']:.0f}th percentile of the reference cohort "
            f"(median {item['dataset_median']:g})."
        )
    for item in subject["weaknesses"]:
        weaknesses.append(f"{item['subject']} mark ({item['score']:g}) is below {WEAKNESS_THRESHOLD:g}.")

    strengths: list[str] = []
    for item in above_median:
        strengths.append(
            f"{item['label']} is at the {item['percentile']:.0f}th percentile of the reference cohort."
        )
    for item in subject["strengths"]:
        strengths.append(f"{item['subject']} is a strong subject ({item['score']:g}).")
    if application.research:
        strengths.append("Has research experience.")

    if prediction:
        summary = (
            f"{application.applicant_name} has an estimated admission probability of "
            f"{prediction['admission_probability'] * 100:.0f}% ({prediction['category']}) for "
            f"{program.name if program else 'the selected programme'}, with an 80% interval of "
            f"{prediction['confidence']['interval'][0] * 100:.0f}%-"
            f"{prediction['confidence']['interval'][1] * 100:.0f}%. "
            f"Eligibility: {eligibility['status']}."
        )
    else:
        summary = (
            f"{application.applicant_name} — eligibility: {eligibility['status']}. "
            "A prediction is not available yet."
        )

    return {
        "applicant_name": application.applicant_name,
        "program": program.name if program else None,
        "department": application.department,
        "academic_summary": {
            "cgpa": application.cgpa,
            "gre_score": application.gre_score,
            "toefl_score": application.toefl_score,
            "university_rating": application.university_rating,
            "sop": application.sop,
            "lor": application.lor,
            "research": application.research,
        },
        "percentiles": percentiles,
        "subject_analysis": subject,
        "eligibility": eligibility,
        "prediction": prediction,
        "prediction_error": prediction_error,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "summary": summary,
        "data_sources": {
            "reference_cohort": "Graduate Admissions training dataset (Admission_Predict_Ver1.1.csv)",
            "prediction_model": prediction["model_version"] if prediction else None,
        },
    }

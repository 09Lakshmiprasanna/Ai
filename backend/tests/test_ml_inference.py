import pytest

from conftest import token, valid_application
from ml.explainability import explain, get_feature_importance
from ml.predict_regression import (
    PredictionInputError,
    load_artifact,
    predict,
    predict_admission_score,
    training_ranges,
)

FEATURES = {
    "gre_score": 320,
    "toefl_score": 110,
    "university_rating": 4,
    "sop": 4.0,
    "lor": 4.0,
    "cgpa": 8.5,
    "research": 1,
}


def test_artifact_is_loaded_once():
    first = load_artifact("linear_regression")
    second = load_artifact("linear_regression")
    assert first is second
    assert first["features"] == [
        "GRE Score",
        "TOEFL Score",
        "University Rating",
        "SOP",
        "LOR",
        "CGPA",
        "Research",
    ]


def test_prediction_is_deterministic_and_bounded():
    first = predict(dict(FEATURES))
    second = predict(dict(FEATURES))
    assert first["admission_probability"] == second["admission_probability"]
    assert 0.0 <= first["admission_probability"] <= 1.0
    assert first["model_version"].startswith("linear_regression@")
    assert first["uncertainty"]["interval_80"][0] <= first["admission_probability"]


def test_invalid_and_missing_inputs_rejected():
    with pytest.raises(PredictionInputError) as missing:
        predict({"cgpa": 8.0})
    assert "gre_score" in missing.value.field_errors

    with pytest.raises(PredictionInputError) as out_of_domain:
        predict({**FEATURES, "gre_score": 500})
    assert "gre_score" in out_of_domain.value.field_errors


def test_out_of_distribution_is_flagged():
    result = predict({**FEATURES, "gre_score": 265})
    assert any(flag["field"] == "gre_score" for flag in result["out_of_distribution"])
    assert training_ranges()["GRE Score"][0] > 265


def test_explanation_matches_served_model_and_is_additive():
    result = predict(dict(FEATURES))
    explanation = explain(dict(FEATURES))
    assert explanation["model_version"] == result["model_version"]
    assert explanation["additivity_verified"] is True
    total = sum(item["contribution"] for item in explanation["contributions"])
    assert abs(total + explanation["base_value"] - result["raw_output"]) < 1e-4
    assert explanation["contributions"][0]["label"]


def test_global_importance_is_not_presented_as_instance_explanation():
    global_importance = get_feature_importance("linear_regression")
    instance = explain(dict(FEATURES))
    assert set(global_importance) == set(instance["contributions"][i]["feature"] for i in range(7))
    assert "Relative to the model's average applicant" in instance["explanation"]


def test_model_evaluation_metrics_are_real():
    result = predict(dict(FEATURES))
    assert result["metrics"]["r2"] > 0.75
    assert result["metrics"]["mae"] < 0.06


def test_api_prediction_matches_offline_prediction(client, users):
    student = token(client, "student", "StudentPass123")
    response = client.post("/api/v1/predictions", json=FEATURES, headers=student)
    assert response.status_code == 200, response.text
    payload = response.json()
    expected = predict(dict(FEATURES))
    assert payload["admission_probability"] == expected["admission_probability"]
    assert payload["model_version"] == expected["model_version"]
    assert payload["contributions"] == explain(dict(FEATURES))["contributions"]


def test_admission_prediction_persisted_on_application(client, users, program, db_session):
    from app.models.application import Application

    student = token(client, "student", "StudentPass123")
    created = client.post("/api/v1/applications", json=valid_application(program.id), headers=student)
    assert created.status_code == 201
    row = db_session.query(Application).filter(Application.id == created.json()["id"]).one()
    wrapper = predict_admission_score(dict(FEATURES))
    assert row.admission_probability == wrapper["estimated_admission_score"]

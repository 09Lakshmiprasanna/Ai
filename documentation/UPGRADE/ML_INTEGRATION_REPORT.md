# ML Integration & Evaluation Report

## Served model

| Item | Value |
|---|---|
| Artifact | `models/reg_linear_regression.joblib` (unmodified) |
| Model version | `linear_regression@cb83ea0a1ba4` (SHA-256 prefix of the artifact) |
| Task | Regression on `Chance of Admit` (Graduate Admissions dataset) |
| Features | GRE Score, TOEFL Score, University Rating, SOP, LOR, CGPA, Research |
| Held-out R² | 0.8212 |
| Held-out MAE | 0.0480 |
| Held-out RMSE | 0.0679 |

Selection basis: this repository's own `models/regression_results.json` ranks linear regression first on both R² and MAE. The previous default (`gradient_boosting`) remains available and selectable via `ADMISSION_MODEL`; no artifact was retrained or replaced.

## Prediction pipeline

1. Strict validation of all seven features against dataset-informed domains (`ml/predict_regression.py`). Missing values raise `PredictionInputError`; no default substitution is performed.
2. The artifact (and its scaler) is loaded once per process via `lru_cache`. Input is assembled as a named DataFrame so preprocessing matches training exactly.
3. Raw model output is clipped to [0, 1] for display; the raw value is retained for explanation additivity and the `clipped` flag records when this happened.
4. Category thresholds are configurable: Low <0.50, Moderate <0.75, High <0.90, Very High otherwise.
5. Uncertainty is the held-out RMSE-based 80% interval (±1.2816 × RMSE). This is a *statistical* interval, not a calibrated probability of admission.
6. Out-of-distribution inputs (outside the observed training range yet inside the hard domain) are flagged and the reliability field drops to `low`.

## Explainability

`ml/explainability.py` builds SHAP explainers from the exact artifact used for inference:

- Linear/Ridge models → `shap.LinearExplainer` with a 200-row scaled training background.
- Tree models → `shap.TreeExplainer` of the same tree artifact.
- Fallback for linear models → exact analytic Linear-SHAP decomposition.
- Every explanation computes `base_value + Σ contributions` and asserts agreement with the raw model output (`additivity_verified`). A failed check would be surfaced, not hidden.

Verified on a representative profile: base 0.7213, contributions summing to +0.0324, raw output 0.7537, additivity error 0.0. Global feature importance is reported separately and is never presented as an individual explanation.

## Evaluation evidence

| Check | Result |
|---|---|
| Model loading verification | Pass — cached artifact, version exposed on `/health` and every prediction |
| Preprocessing consistency | Pass — named features in artifact order; same scaler as training |
| Prediction validity | Pass — deterministic, bounded, finite; invalid input rejected |
| Data leakage | Pass — "Chance of Admit" is the target only; seven features only |
| Explainability | Pass — SHAP on served model; additivity verified |
| Bias / fairness | Not run — the dataset contains no protected attributes suitable for a defensible subgroup analysis; see limitations |
| Online/offline parity | Pass — API prediction equals direct `predict()` output to four decimals |

## Responsible-use statement

The probability is an advisory estimate derived from historical data. It is not a guarantee, not a decision, and is explicitly excluded from merit ranking. Final decisions require institutional rules and authorised human review.

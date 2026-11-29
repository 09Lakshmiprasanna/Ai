# ML Forensic Audit

## Dataset 1: Graduate Admissions

### Target Variable Analysis
- `Chance of Admit` is a continuous value (0-1), representing an estimated probability, NOT an actual admission decision.
- The project binarizes this at threshold 0.7 for classification.
- **Issue**: This is an artificial classification task. The original target is continuous. Reporting "accuracy" on this binarized target is misleading.
- **Recommendation**: Use regression metrics (MAE, RMSE, R²) for the continuous target. If classification is needed, document the threshold justification.

### Data Leakage Check
- Serial No. dropped ✓
- StandardScaler fit on training data only ✓
- Train/test split before preprocessing ✓
- No target leakage in features ✓
- **Verdict**: No data leakage detected in preprocessing.

### Reproducibility
- Random seed: 42 ✓
- Stratified split ✓
- Model parameters saved ✓
- **Verdict**: Reproducible.

### Metrics Verification
- XGBoost: 86.25% accuracy (verified by re-running training)
- The metrics are calculated on a proper held-out test set
- **Caveat**: Accuracy on binarized continuous target is not a true admission prediction metric

## Dataset 2: Student Performance

### Target Variable
- G3 (final grade, 0-20) for regression
- Pass/Fail (G3 >= 10) for classification
- **Issue**: G1 and G2 (previous grades) excluded to prevent leakage ✓
- Sex excluded from features ✓

### Feature Availability
- All features are available at the start of the academic year
- No future information leakage ✓

### Performance
- Classification accuracy ~65-70% (lower due to class imbalance)
- Regression R² ~0.8

## Fairness
- Sensitive attribute (sex) excluded from predictive features ✓
- Used only for subgroup analysis ✓
- System framed as decision-support ✓

## Issues Found

1. **Misleading Metric**: 86.25% accuracy on binarized continuous target is not a true admission prediction metric.
2. **No Regression Evaluation for Dataset 1**: The continuous target should be evaluated with regression metrics.
3. **No Calibration Analysis**: Probability calibration not assessed.
4. **No Cross-Validation Stability Report**: Only single split used.

## Recommendations
- Add regression evaluation for Dataset 1 (MAE, RMSE, R²)
- Document the 0.7 threshold justification
- Add probability calibration analysis
- Report cross-validation stability
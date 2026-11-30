# ML Remediation Report

## Original Defect
- 86.25% classification accuracy on binarized continuous target (Chance of Admit >= 0.7)
- This was misleading as the target is continuous (0-1), not a binary admission decision

## Remediation
- Created regression pipeline (ml/train_regression.py)
- Evaluated 6 regressors: Linear, Ridge, Random Forest, Gradient Boosting, SVR, XGBoost
- Best model: Gradient Boosting (R²=0.796, MAE=0.050, RMSE=0.073)
- Created predict_regression.py for inference
- Updated backend predictions endpoint to use regression model
- Updated test to verify regression output

## Results Before/After
- Before: 86.25% accuracy (misleading classification on binarized target)
- After: R²=0.796, MAE=0.050 (proper regression on continuous target)

## Dataset 2
- Student Performance: regression (G3 grade) + classification (pass/fail)
- No changes needed (already properly separated)

## Status: REMEDIATED ✓
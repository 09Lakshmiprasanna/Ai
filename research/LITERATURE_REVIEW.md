# Literature Review

## Comparative Analysis of Related Research

| Paper | Year | Methodology | Dataset | Main Findings | Research Gap |
|---|---|---|---|---|---|
| LLM-Augmented and Fair ML Framework for University Admission Prediction | 2025 | ML/DL/LLM fusion with fairness analysis | ~2,350 merged records | Stacked ensemble 91.0% accuracy; LR baseline 89.5% | Limited demographic fairness variables; LLM feature proof-of-concept |
| Hybrid ML Approach for Graduate Admission Prediction | 2026 | XGBoost + residual refinement KNN | 13,000 GradCafe records | 87% accuracy; university quality metrics strongly influence decisions | Self-reported data; no fairness analysis |
| Admission Prediction in Undergraduate Applications: Interpretable DL | 2024 | Interpretable deep learning | Multi-modal (text + structured) | DL models capture complex patterns; transparency remains challenge | Limited text data; small samples |
| Quantifying Holistic Review: Multi-Modal College Admissions | 2025 | CAPS weight fusion (LR + XGBoost + expert) | Holistic review data | Fused weights provide interpretable holistic scores | Expert weights introduce subjectivity |
| Algorithms for College Admissions Decision Support | 2024 | Review of ML decision support | Various | ML identifies complex relationships; policy impacts model design | No single implemented model |
| Two-Stage PNN-SVM Ensemble for HE Admission | 2023 | PNN + SVM two-stage | Admission applicant data | 94% accuracy; ensemble superiority | Limited dataset; overfitting risk |
| Using ML to Understand Physics Graduate Admissions | 2019 | Supervised ML on academic features | Single university physics PhD | GPA + GRE strong predictors | Single institution; no non-cognitive factors |
| Predicting Undergraduate Applicants for Enrollment | 2024 | Binary classification ML | Enrollment applicant data | Ensemble methods outperform; interpretable factors | Single institution; selection bias |
| Educational Data Mining: Student Performance Prediction | 2024 | Classification techniques on behavioral data | Student behavioral data | Behavioral features predict performance | Limited to classroom behaviors |
| Students' Academic Performance Prediction Using EDM | 2023 | Systematic review of EDM methods | Multiple EDM datasets | Comprehensive review of prediction methods | No unified framework |
| AI-Based Predictive Analytics in Higher Education Admissions | 2025 | Review of AI in admissions/enrollment | Various | Predictive analytics improves enrollment management | Data quality and ethical challenges |
| Prediction of Admission Decisions (Korea) | 2026 | 5 ML algorithms on holistic review | 1,554 Korean applicants | XGBoost best; interview scores important | Single country context |
| Student Academic Performance Prediction (systematic) | 2024 | Systematic review of 80 studies | Multiple | Synthesizes EDM approaches | No new empirical contribution |
| A Comparative Study on University Admission Predictions | 2022 | 8 ML algorithms + MLP | UCLA graduate data | Hybrid/stacked models > individual; 79%+ accuracy | Small dataset (500 records) |
| Trading Off Performance and Human Oversight in Admissions | 2024 | Transformer-based dropout prediction | Danish HE admissions | ML outperforms current ranking; human oversight needed | Dropout != admission prediction |

## Key Themes

1. **Ensemble methods consistently outperform single classifiers** in admission prediction tasks.
2. **Academic features** (GRE, GPA, TOEFL, CGPA) are the strongest predictors of admission outcomes.
3. **Explainability** (SHAP, feature importance, LIME) is increasingly important but underutilized.
4. **Fairness** remains a critical and underexplored dimension in admission ML systems.
5. **Human oversight** is consistently emphasized as essential — ML should support, not replace, human decisions.
6. **Data limitations** (small samples, single institutions, self-reported data) are common across studies.
7. **Policy context** (affirmative action, holistic review) significantly affects model design and deployment.

## Identified Research Gaps

1. **Integrated decision-support system**: Most studies focus on model development in isolation; few build complete end-to-end systems with frontend, backend, and deployment.
2. **Dual-dataset approach**: Few studies combine admission prediction with student performance profiling using complementary datasets.
3. **Explainable AI in practice**: While SHAP is mentioned, few systems provide real-time, user-facing explanations.
4. **Fairness auditing in deployed systems**: Fairness analysis is often theoretical; few systems implement ongoing fairness monitoring.
5. **Reproducibility**: Many studies lack reproducible pipelines with versioned code, data, and models.
6. **Responsible-use framing**: Few systems explicitly frame themselves as decision-support tools with human-review requirements.
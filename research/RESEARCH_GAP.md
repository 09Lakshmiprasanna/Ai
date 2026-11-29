# Research Gap

## Primary Research Gap

**There is a lack of integrated, reproducible, explainable, and responsibly-framed machine learning decision-support systems for academic admissions that combine admission outcome prediction with predictive student profiling using complementary datasets.**

## Detailed Gap Analysis

### Gap 1: End-to-End System Integration
Most existing research focuses on model development in isolation. While individual studies demonstrate ML models for admission prediction, few build complete systems with:
- A functional web frontend for admissions personnel
- A production-grade Python backend with API
- Database persistence for applicant records
- Real-time ML inference
- Deployed, publicly accessible application

**This project addresses this gap** by building a complete full-stack application.

### Gap 2: Dual-Dataset Complementary Analysis
Existing studies typically use a single dataset. Few combine:
- An admission-focused dataset (predicting historical admission outcomes)
- A performance-focused dataset (predicting future academic success)

**This project addresses this gap** by using two complementary datasets, clearly distinguishing between admission prediction and performance prediction tasks.

### Gap 3: Explainable AI in Deployed Systems
While SHAP and feature importance are mentioned in literature, few systems provide user-facing, real-time explanations integrated into the application interface.

**This project addresses this gap** by implementing SHAP-based explanations displayed directly in the prediction interface.

### Gap 4: Responsible-Use Framing
Many ML admission systems are presented as autonomous decision-makers. Few explicitly frame themselves as decision-support tools with:
- Clear human-review requirements
- Probability estimates (not guarantees)
- Uncertainty communication
- Fairness limitations documentation

**This project addresses this gap** by implementing responsible-use disclaimers and framing predictions as estimates requiring human review.

### Gap 5: Reproducibility
Many studies lack reproducible pipelines with versioned code, data, and models.

**This project addresses this gap** by providing Docker deployment, pinned dependencies, reproducible training scripts, and comprehensive documentation.
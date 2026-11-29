# Base Research Papers

Foundational papers establishing the background for this research project:
"A Machine Learning-Driven Academic Admission System with Predictive Student Profiling"

---

## Base Paper 1

**Title:** Predicting Undergraduate Applicants for Enrollment Using Binary Classification Machine Learning Techniques
**Authors:** Guillermo et al.
**Year:** 2024
**Journal:** Applied Sciences
**Source:** Semantic Scholar
**Link:** https://www.semanticscholar.org/paper/Predicting-Undergraduate-Applicants-for-Enrollment-Guillermo/e6fb908cd1f045a6127b1732cd0cadb51135e17a

**Research Objective:** Examine the use of binary classification machine learning techniques to predict undergraduate applicant enrollment decisions, providing a multi-faceted interpretability approach bridging machine learning performance and educational relevance.

**Methodology:** Applied multiple machine learning classifiers (logistic regression, random forest, XGBoost, SVM, etc.) to applicant data with academic and demographic variables. Evaluated with stratified cross-validation.

**Algorithms Used:** Logistic Regression, Random Forest, XGBoost, Support Vector Machine, Gradient Boosting

**Findings:** Demonstrated that ensemble-based methods outperform single classifiers for applicant enrollment prediction. The multi-modal interpretability approach successfully explains dynamic factors influencing student adaptability.

**Limitations:** Limited to a single institution's applicant pool; potential selection bias; generalizability across institutions not fully validated.

**Relevance to This Project:** Establishes the foundation for using ML classification in academic admission prediction. Provides methodological guidance for applicant-level prediction and interpretability.

---

## Base Paper 2

**Title:** Two-Stage PNN-SVM Ensemble for Higher Education Admission Prediction
**Authors:** Zub, Khrystyna; Zhezhnych, P.; Strauss, C.
**Year:** 2023
**Journal:** Big Data and Cognitive Computing
**Source:** Semantic Scholar

**Research Objective:** Develop a two-stage ensemble model combining Probabilistic Neural Network (PNN) and Support Vector Machine (SVM) for predicting higher education admission decisions with high accuracy.

**Methodology:** Two-stage pipeline: PNN for initial probability estimation, SVM for refined classification. Evaluated on admission applicant data with academic features.

**Algorithms Used:** Probabilistic Neural Network, Support Vector Machine, ensemble stacking

**Findings:** Achieved 94% accuracy in admission prediction. Demonstrated superiority of two-stage ensemble over single classifiers in comparison stages. Suitable for integration into intellectual decision-support systems for entrant admission.

**Limitations:** Tested on limited dataset; computational complexity of two-stage pipeline; potential overfitting not fully addressed.

**Relevance to This Project:** Provides evidence that ensemble methods achieve high accuracy in admission prediction. Supports the use of SVM and ensemble approaches in this project's model comparison.

---

## Base Paper 3

**Title:** Using Machine Learning to Understand Physics Graduate School Admissions
**Authors:** (arXiv preprint)
**Year:** 2019
**Source:** arXiv
**Link:** https://arxiv.org/html/1907.01570v2

**Research Objective:** Apply supervised machine learning to predict physics PhD program admission decisions using applicants' undergraduate GPAs, institutions, research interests, and GRE scores. Understand which factors are most predictive of admission.

**Methodology:** Collected admissions data from a large Midwestern public research university with decentralized admissions. Applied supervised ML algorithms to predict admission. Analyzed feature importance.

**Algorithms Used:** Supervised machine learning (various classifiers), feature importance analysis

**Findings:** Using only undergraduate GPA and physics GRE score, the model could predict admission with reasonable accuracy. Demonstrates that traditional academic metrics (GPA, GRE) are strong predictors of graduate admission.

**Limitations:** Single institution; limited to physics program; historical data may reflect biases; did not include non-cognitive competencies.

**Relevance to This Project:** Directly relevant to admission prediction using academic features. Supports the use of GPA and standardized test scores as key features. Highlights the importance of including non-cognitive factors in future work.

---

## Base Paper 4

**Title:** LLM-Augmented and Fair Machine Learning Framework for University Admission Prediction
**Authors:** (arXiv preprint)
**Year:** 2025
**Source:** arXiv
**Link:** https://arxiv.org/html/2509.22560v1

**Research Objective:** Propose a fairness-aware framework for university admission prediction that fuses machine learning, deep learning, and LLM feature extraction. Addresses both accuracy and fairness in admission decisions.

**Methodology:** Consolidated multiple datasets (graduate, undergraduate, high school contexts, ~2,350 records). Rigorous cleaning and feature engineering. Benchmarked logistic regression, Naïve Bayes, random forests, deep neural networks, and stacked ensemble. Applied SHAP for explainability.

**Algorithms Used:** Logistic Regression, Naïve Bayes, Random Forest, Deep Neural Network, Stacked Ensemble

**Findings:** Logistic regression was a strong interpretable baseline (89.5% accuracy); stacked ensemble led performance (91.0%). Feature importance showed academic metrics (GRE, TOEFL, CGPA) were most predictive. Identified anomalous patterns in data requiring cleaning.

**Limitations:** Datasets merged from different contexts; LLM feature is proof-of-concept; fairness analysis limited to available demographic variables.

**Relevance to This Project:** Highly relevant — directly addresses admission prediction with fairness and explainability. Supports the use of SHAP for explainability and fairness-aware modeling. Provides methodological template for this project.

---

## Base Paper 5

**Title:** Algorithms for College Admissions Decision Support: Impacts of Policy Change and Inherent Variability
**Authors:** (arXiv preprint)
**Year:** 2024
**Source:** arXiv
**Link:** https://arxiv.org/html/2407.11199v1

**Research Objective:** Examine machine learning models for college admissions decision support, considering policy changes (affirmative action ban) and inherent variability in admissions decisions. Explores how ML can identify complex relationships between application information and admissions decisions.

**Methodology:** Reviewed literature on ML in admissions; examined ranking algorithms for applicant prioritization; discussed impacts of policy changes on model design.

**Algorithms Used:** Various ML models for ranking and classification

**Findings:** ML models can identify complex relationships between application data and admission decisions. Historical models that considered race as a factor must be redesigned post-affirmative action ban. Highlights the importance of human oversight in algorithmic admissions.

**Limitations:** Primarily a review/policy paper; does not provide a single implemented model; focuses on US context.

**Relevance to This Project:** Strongly supports the decision-support (not autonomous decision) framing of this project. Emphasizes human oversight, fairness, and policy awareness in admission ML systems. Directly informs the responsible-use disclaimer requirements.
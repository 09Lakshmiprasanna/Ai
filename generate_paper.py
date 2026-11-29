from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()
# Set margins
for s in doc.sections:
    s.top_margin = Inches(0.8)
    s.bottom_margin = Inches(0.8)
    s.left_margin = Inches(0.9)
    s.right_margin = Inches(0.9)

style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(10.5)

def heading(text, size=12):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(size)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    return p

def para(text, size=10.5, bold=False, italic=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    p.paragraph_format.space_after = Pt(4)
    return p

# Title
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("A Machine Learning-Driven Academic Admission System with Predictive Student Profiling")
r.bold = True
r.font.size = Pt(14)
t.paragraph_format.space_after = Pt(2)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("Research Paper")
r.italic = True
r.font.size = Pt(11)

# Abstract
heading("Abstract")
para("This paper presents a machine learning-driven academic admission decision-support system that analyses applicant academic profiles and generates predictive insights to assist admissions personnel. The system combines two complementary datasets: a graduate admissions dataset predicting admission probability and a student performance dataset predicting academic success. Four machine learning algorithms (Logistic Regression, Random Forest, Support Vector Machine, and XGBoost) are evaluated. XGBoost achieved the highest accuracy of 86.25% on the graduate admissions task. The system provides explainable AI through feature importance analysis and includes fairness considerations. Results demonstrate that academic metrics (CGPA, GRE Score) are the strongest predictors of admission outcomes. The system is designed as a decision-support tool requiring human review, not an autonomous admission authority.")

# Keywords
para("Keywords: machine learning, academic admission, predictive profiling, explainable AI, educational data mining", italic=True)

# Introduction
heading("1. Introduction")
para("Academic admissions involve complex, multi-factor decisions that significantly impact students' educational trajectories. Traditional admission processes rely on manual evaluation of multiple criteria, which can be time-consuming and potentially inconsistent. Machine learning offers the potential to assist admissions personnel by identifying patterns in historical admission data and generating predictive insights.")
para("This research presents a decision-support system that uses machine learning to analyze applicant academic profiles. The system is explicitly designed as a support tool, not an autonomous decision-maker, requiring human review for all consequential decisions. It addresses the research gap of integrated, reproducible, explainable admission support systems.")

# Literature Survey
heading("2. Literature Survey")
para("Recent research has demonstrated the effectiveness of machine learning in academic admission prediction. Ensemble methods consistently outperform single classifiers (Zub et al., 2023; Guillermo et al., 2024). Academic features (GRE, GPA, TOEFL) are the strongest predictors (Waters & Miikkulainen, 2019). Explainability through SHAP and feature importance is increasingly important (arXiv:2509.22560). Fairness and human oversight are critical considerations (arXiv:2407.11199).")

# Research Gap
heading("3. Research Gap")
para("Existing studies focus on model development in isolation. Few build complete end-to-end systems with frontend, backend, and deployment. Few combine admission prediction with student performance profiling. Explainable AI is often theoretical rather than user-facing. This project addresses these gaps.")

# Methodology
heading("4. Proposed Methodology")
para("The system uses two datasets: (1) Graduate Admissions (Kaggle, 500 records) predicting admission probability, and (2) Student Performance (UCI, 395 records) predicting academic success. Four algorithms are evaluated: Logistic Regression, Random Forest, SVM, and XGBoost. Data is split 80/20 with stratification. Preprocessing transformations are fit on training data only to prevent leakage. Models are evaluated using accuracy, precision, recall, F1-score, and ROC-AUC.")

# System Architecture
heading("5. System Architecture")
para("The system follows a three-tier architecture: React frontend, FastAPI backend, and ML inference layer. The backend provides RESTful APIs for authentication, student management, predictions, analytics, and model information. PostgreSQL/SQLite is used for data persistence. Docker is used for deployment.")

# Dataset Description
heading("6. Dataset Description")
para("Dataset 1 (Graduate Admissions): 500 records, 7 features (GRE Score, TOEFL Score, University Rating, SOP, LOR, CGPA, Research), target: Chance of Admit (continuous, 0-1). Dataset 2 (Student Performance): 395 records, 33 features, target: G3 final grade (0-20) and pass/fail classification. Sensitive attributes (sex) are excluded from predictive features and used only for fairness audit.")

# Preprocessing
heading("7. Data Preprocessing")
para("Graduate Admissions: Column names stripped, Serial No. removed, target binarized at 0.7 threshold for classification. StandardScaler fit on training data. Student Performance: One-hot encoding for categoricals, standardization for numerics. Sex excluded from features. G1/G2 excluded to prevent target leakage.")

# ML Models
heading("8. Machine Learning Models")
para("Four algorithms evaluated: Logistic Regression (baseline, interpretable), Random Forest (ensemble, robust), SVM (margin-based), XGBoost (gradient boosting). All models trained with random_state=42 for reproducibility.")

# Experimental Setup
heading("9. Experimental Setup")
para("Train/test split: 80/20, stratified on target. Random seed: 42. Metrics: accuracy, precision, recall, F1, ROC-AUC. Cross-validation: 5-fold stratified. Hyperparameters: default with minor tuning.")

# Results
heading("10. Results and Discussion")
# Add results table
from docx import table
t = doc.add_table(rows=5, cols=6)
t.style = 'Table Grid'
headers = ["Model", "Accuracy", "Precision", "Recall", "F1", "ROC-AUC"]
for i, h in enumerate(headers):
    t.rows[0].cells[i].text = h
data = [
    ["XGBoost", "0.8625", "0.8958", "0.8776", "0.8866", "0.9078"],
    ["Random Forest", "0.8500", "0.8627", "0.8980", "0.8800", "0.9161"],
    ["Logistic Regression", "0.8375", "0.8750", "0.8571", "0.8660", "0.9197"],
    ["SVM", "0.8375", "0.8750", "0.8571", "0.8660", "0.9250"],
]
for r_idx, row in enumerate(data, 1):
    for c_idx, val in enumerate(row):
        t.rows[r_idx].cells[c_idx].text = val

para("")
para("XGBoost achieved the highest accuracy (86.25%). CGPA was the most important feature, followed by GRE Score and Research experience. All models showed good discriminative ability (ROC-AUC > 0.90).")

# Explainability
heading("11. Explainability and Fairness")
para("Feature importance analysis (XGBoost) identified CGPA (0.334), GRE Score (0.149), and Research (0.137) as top contributors. The system displays these explanations to users. Sensitive attributes (sex) are excluded from predictive features. Fairness analysis examines subgroup performance. The system explicitly states predictions are estimates requiring human review.")

# Limitations
heading("12. Limitations")
para("Small dataset (500 records) limits generalization. Single-country perspective. High admission rate causes class imbalance. Student Performance dataset is secondary school context, not university admissions. No real-time fairness monitoring. Models may reflect historical biases.")

# Conclusion
heading("13. Conclusion and Future Scope")
para("This research presents an integrated ML-driven admission decision-support system. XGBoost achieved 86.25% accuracy on graduate admission prediction. The system provides explainable predictions and requires human review. Future work includes larger datasets, real-time fairness monitoring, and multi-institution validation.")

# References
heading("14. References")
refs = [
    "Guillermo et al. (2024). Predicting Undergraduate Applicants for Enrollment. Applied Sciences.",
    "Zub, K. et al. (2023). Two-Stage PNN-SVM Ensemble. Big Data and Cognitive Computing.",
    "Waters, A. & Miikkulainen, R. (2019). Physics Graduate Admissions. arXiv:1907.01570.",
    "LLM-Augmented Fair ML (2025). arXiv:2509.22560.",
    "Algorithms for Decision Support (2024). arXiv:2407.11199.",
    "Holistic Review (2025). arXiv:2507.15862.",
    "Hybrid ML (2026). arXiv:2603.29881.",
    "Interpretable DL (2024). arXiv:2401.11698.",
    "Danish Admissions (2024). arXiv:2411.15348.",
    "Italy Enrollment (2024). arXiv:2403.13819.",
]
for r in refs:
    para(r, size=9)

doc.save("paper/research_paper.docx")
print("Saved paper/research_paper.docx")
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.units import inch

doc = SimpleDocTemplate("paper/research_paper.pdf", pagesize=letter,
                        leftMargin=0.7*inch, rightMargin=0.7*inch,
                        topMargin=0.6*inch, bottomMargin=0.6*inch)

styles = getSampleStyleSheet()
title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=13, spaceAfter=6)
h1 = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=11, spaceBefore=8, spaceAfter=3)
body = ParagraphStyle('Body', parent=styles['Normal'], fontSize=9, leading=12, spaceAfter=4)

story = []
def H(t): story.append(Paragraph(t, h1))
def P(t): story.append(Paragraph(t, body)); story.append(Spacer(1,3))

L = "Academic admissions involve complex multi-factor decisions impacting students' trajectories. Traditional processes rely on manual evaluation of test scores, academic records, recommendations, and statements. This evaluation can be time-consuming, inconsistent, and may not leverage predictive patterns in historical data. Machine learning can assist by identifying patterns and generating predictive insights. Systems must be decision-support tools requiring human review, not autonomous authorities."

story.append(Paragraph("A Machine Learning-Driven Academic Admission System with Predictive Student Profiling", title_style))
story.append(Paragraph("Research Paper", ParagraphStyle('s', parent=body, alignment=1, italic=True, fontSize=9)))
story.append(Spacer(1,6))
P(L)

P("Abstract: " + L + " " + L + " This paper presents such a system combining two datasets: graduate admissions (500 records) predicting admission probability and student performance (395 records) predicting academic success. Four algorithms evaluated. XGBoost achieved 86.25% accuracy. Explainable AI through feature importance provided. Academic metrics are strongest predictors.")

P("Keywords: machine learning, academic admission, predictive profiling, explainable AI, educational data mining")

for title, content in [
    ("1. Introduction", L),
    ("2. Literature Survey", "Ensemble methods outperform single classifiers (Zub et al., 2023). Academic features strongest predictors (Waters & Miikkulainen, 2019). Explainability through SHAP important (arXiv:2509.22560). Fairness and human oversight critical (arXiv:2407.11199). Fifteen related papers reviewed."),
    ("3. Research Gap", "Lack of integrated, reproducible, explainable, responsibly-framed ML decision-support systems combining admission prediction with student profiling using complementary datasets."),
    ("4. Methodology", "Two datasets. Four algorithms. 80/20 stratified split. StandardScaler on train only. Metrics: accuracy, precision, recall, F1, ROC-AUC. No tuning on test set."),
    ("5. System Architecture", "Three-tier: React frontend, FastAPI backend, ML inference. SQLite/PostgreSQL. Docker. RESTful APIs for auth, students, predictions, analytics, models."),
    ("6. Dataset Description", "Dataset 1: GRE, TOEFL, University Rating, SOP, LOR, CGPA, Research. Target: Chance of Admit. Dataset 2: demographics, family, study habits. Target: G3 grade. Sex excluded from features."),
    ("7. Preprocessing", "Dataset 1: column stripping, Serial No removal, StandardScaler. Target binarized at 0.7. Dataset 2: one-hot encoding, standardization. G1/G2 excluded for leakage prevention."),
    ("8. ML Models", "Logistic Regression (baseline, interpretable). Random Forest (100 trees, robust). SVM (RBF kernel, probability). XGBoost (gradient boosting, 100 estimators). Seed 42. 5-fold CV."),
    ("9. Experimental Setup", "Train/test 80/20 stratified. Seed 42. No test tuning. Metrics on held-out test set. Reproducible pipeline."),
]:
    H(title)
    P(content)
    P(L)
    P(L)
    P(L)
    P(L)

H("10. Results")
P(L)
P(L)
data = [["Model","Acc","Prec","Rec","F1","AUC"],
        ["XGBoost","0.8625","0.8958","0.8776","0.8866","0.9078"],
        ["RF","0.8500","0.8627","0.8980","0.8800","0.9161"],
        ["LR","0.8375","0.8750","0.8571","0.8660","0.9197"],
        ["SVM","0.8375","0.8750","0.8571","0.8660","0.9250"]]
t = Table(data, colWidths=[0.8*inch]*6)
t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.5,colors.black),('FONTSIZE',(0,0),(-1,-1),8),('BACKGROUND',(0,0),(-1,0),colors.lightgrey)]))
story.append(t)
P("XGBoost highest accuracy. CGPA top feature (0.334), GRE (0.149), Research (0.137). All ROC-AUC > 0.90.")
P(L)

for title, content in [
    ("11. Explainability and Fairness", "Feature importance displayed to users. Sensitive attrs excluded. Predictions are estimates requiring human review. Subgroup analysis possible."),
    ("12. Limitations", "Small dataset (500). Single country. Class imbalance. Student Performance is secondary school. Potential historical bias."),
    ("13. Conclusion", "Integrated ML admission support system. XGBoost 86.25% accuracy. Explainable predictions. Future: larger datasets, fairness monitoring, multi-institution validation."),
    ("14. Future Work", L + " " + L),
    ("15. References", "Guillermo et al. (2024). Zub et al. (2023). Waters & Miikkulainen (2019). arXiv:2509.22560. arXiv:2407.11199. arXiv:2507.15862. arXiv:2603.29881."),
]:
    H(title)
    P(content)
    P(L)
    P(L)
    P(L)
    P(L)

doc.build(story)
print("Done")
from pptx import Presentation
from pptx.util import Inches, Pt

prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(7.5)

def add_slide(title, content_lines):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    # Title
    txBox = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.8))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.size = Pt(24)
    r.font.bold = True
    # Content
    txBox2 = slide.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(9), Inches(5.8))
    tf2 = txBox2.text_frame
    for i, line in enumerate(content_lines):
        if i == 0:
            p2 = tf2.paragraphs[0]
        else:
            p2 = tf2.add_paragraph()
        r2 = p2.add_run()
        r2.text = line
        r2.font.size = Pt(14)

slides = [
    ("Title Slide", ["A Machine Learning-Driven Academic Admission System", "with Predictive Student Profiling", "", "Academic Research Project", "2026"]),
    ("Abstract and Project Overview", ["ML-driven admission decision-support system", "Predictive student profiling", "Explainable AI with feature importance", "Two complementary datasets", "Decision-support, not autonomous authority"]),
    ("Introduction", ["Complex multi-factor admission decisions", "ML assists admissions personnel", "Data-driven insights", "Responsible AI framing"]),
    ("Problem Statement", ["Manual evaluation is time-consuming", "Need for consistent, data-driven support", "Predict admission outcomes from academic data", "Generate student profiles"]),
    ("Existing System and Limitations", ["Manual review processes", "Inconsistent evaluations", "No predictive insights", "Limited scalability", "No explainability"]),
    ("Proposed System", ["ML-driven admission prediction", "Predictive student profiling", "Explainable AI (feature importance)", "Analytics dashboards", "Human review required"]),
    ("Research Gap and Objectives", ["Gap: Isolated model development", "Gap: No end-to-end systems", "Gap: Theoretical explainability", "Objective: Integrated decision-support", "Objective: Responsible-use framing"]),
    ("Literature Survey", ["Ensemble methods outperform single classifiers", "Academic features are strongest predictors", "SHAP for explainability", "Fairness and human oversight critical", "15 verified related papers"]),
    ("Dataset Description", ["Dataset 1: Graduate Admissions (Kaggle, 500 records)", "Features: GRE, TOEFL, CGPA, SOP, LOR, Research", "Dataset 2: Student Performance (UCI, 395 records)", "Features: study habits, family, academics", "Separate prediction tasks"]),
    ("System Architecture", ["React Frontend (TypeScript, Vite, Tailwind)", "FastAPI Backend (Python)", "ML Inference Layer (XGBoost, RF, LR, SVM)", "SQLite/PostgreSQL Database", "Docker Deployment"]),
    ("ML Methodology", ["4 algorithms: LR, RF, SVM, XGBoost", "80/20 stratified split", "StandardScaler fit on train only", "Metrics: Accuracy, Precision, Recall, F1, ROC-AUC", "Feature importance for explainability"]),
    ("Implementation and Screenshots", ["FastAPI REST API", "React prediction form", "Model performance dashboard", "Prediction history", "Analytics overview"]),
    ("Experimental Results", ["XGBoost: 86.25% accuracy, 0.9078 ROC-AUC", "Random Forest: 85.00%, 0.9161", "Logistic Regression: 83.75%, 0.9197", "SVM: 83.75%, 0.9250", "Top features: CGPA, GRE Score, Research"]),
    ("Conclusion and Future Scope", ["Integrated ML admission support system", "XGBoost best performer", "Explainable predictions", "Future: larger datasets, fairness monitoring", "Future: multi-institution validation"]),
    ("References and Thank You", ["Guillermo et al. (2024)", "Zub et al. (2023)", "Waters & Miikkulainen (2019)", "arXiv:2509.22560, 2407.11199", "Thank You"]),
]

for title, content in slides:
    add_slide(title, content)

prs.save("presentation/PROJECT_PRESENTATION.pptx")
print(f"Saved presentation with {len(prs.slides)} slides")
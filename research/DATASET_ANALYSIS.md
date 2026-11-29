# Dataset Analysis

## Dataset 1: Graduate Admissions Dataset

### Overview
- **Name:** Graduate Admissions (Kaggle)
- **Source:** Kaggle (mohansacharya/graduate-admissions)
- **Official URL:** https://www.kaggle.com/datasets/mohansacharya/graduate-admissions
- **Publisher:** Mohan S Acharya
- **License:** CC BY-SA 4.0 (Creative Commons Attribution-ShareAlike)
- **Number of Observations:** 500 (Graduate Admissions 2)
- **Number of Features:** 7 input features + 1 target
- **Task:** Predict admission probability (regression) / admission outcome (classification)

### Features
| Feature | Type | Description |
|---------|------|-------------|
| GRE Score | Numeric | Graduate Record Examination score (290-340) |
| TOEFL Score | Numeric | Test of English as a Foreign Language score (92-120) |
| University Rating | Ordinal | University rating (1-5) |
| SOP | Numeric | Statement of Purpose strength (1-5) |
| LOR | Numeric | Letter of Recommendation strength (1-5) |
| CGPA | Numeric | Undergraduate Cumulative GPA (6.8-9.92) |
| Research | Binary | Research experience (0/1) |
| Chance of Admit | Continuous (0-1) | Target: Probability of admission |

### Data Quality
- No missing values
- No duplicate records
- Clean, well-structured data
- Small dataset (500 records) — limits generalization

### Preprocessing Requirements
- Feature scaling (StandardScaler) for distance-based models
- Binarization of target for classification (threshold 0.7)
- Train/test split (80/20, stratified on binned target)

### Limitations
- Small sample size (500 records)
- Single-country perspective (Indian applicants)
- Self-reported data
- High admission rate (~90%+) — class imbalance
- Does not represent real-world admission complexity
- Limited feature set (no extracurriculars, essays, etc.)

### Ethical Considerations
- No sensitive personal attributes (race, gender, religion)
- Academic metrics only
- Should be used as decision-support, not autonomous decision

---

## Dataset 2: Student Performance Dataset (UCI)

### Overview
- **Name:** Student Performance (UCI Machine Learning Repository)
- **Source:** UCI ML Repository
- **Official URL:** https://archive.ics.uci.edu/ml/datasets/Student+Performance
- **Publisher:** Paulo Cortez, University of Minho
- **License:** CC BY 4.0
- **Number of Observations:** 395 (Math course) / 649 (Portuguese course)
- **Number of Features:** 33 attributes
- **Task:** Predict final grade (regression) / pass/fail (classification)

### Features (selected key features)
| Feature | Type | Description |
|---------|------|-------------|
| school | Binary | Student's school (GP/MS) |
| sex | Binary | Student's sex (F/M) |
| age | Numeric | Student's age (15-22) |
| address | Binary | Urban/Rural |
| famsize | Binary | Family size |
| Pstatus | Binary | Parent's cohabitation status |
| Medu | Numeric | Mother's education (0-4) |
| Fedu | Numeric | Father's education (0-4) |
| Mjob | Categorical | Mother's job |
| Fjob | Categorical | Father's job |
| reason | Categorical | Reason to choose school |
| guardian | Categorical | Student's guardian |
| traveltime | Numeric | Home to school travel time |
| studytime | Numeric | Weekly study time |
| failures | Numeric | Number of past class failures |
| schoolsup | Binary | Extra educational support |
| famsup | Binary | Family educational support |
| paid | Binary | Extra paid classes |
| activities | Binary | Extra-curricular activities |
| nursery | Binary | Attended nursery school |
| higher | Binary | Wants to take higher education |
| internet | Binary | Internet access at home |
| romantic | Binary | In a romantic relationship |
| famrel | Numeric | Quality of family relationships |
| freetime | Numeric | Free time after school |
| goout | Numeric | Going out with friends |
| Dalc | Numeric | Workday alcohol consumption |
| Walc | Numeric | Weekend alcohol consumption |
| health | Numeric | Current health status |
| absences | Numeric | Number of school absences |
| G1, G2, G3 | Numeric | First/second/final period grades (0-20) |

### Target Variables
- **G3:** Final grade (0-20) — regression target
- **Pass/Fail:** Derived from G3 (>= 10 = pass) — classification target

### Data Quality
- No missing values
- Some outliers in absences
- Class imbalance in pass/fail (most students pass)
- G1, G2 highly correlated with G3 (potential leakage if used for final prediction)

### Preprocessing Requirements
- One-hot encoding for categorical variables
- Feature scaling for numeric features
- Remove G1, G2 when predicting final performance from initial profile (leakage prevention)
- Train/test split (80/20)

### Limitations
- Single country (Portugal)
- Secondary school context (not university admissions)
- Small sample size
- Historical data (2005-2006)
- Sensitive attributes present (sex) — used only for fairness audit, NOT as prediction feature

### Ethical Considerations
- Contains sensitive attributes (sex) — excluded from predictive features
- Used only for fairness subgroup analysis
- Student-level data — anonymized
- Academic performance prediction can affect student opportunities — requires human review

---

## Dataset Relationship and Task Separation

| Aspect | Dataset 1 (Graduate Admissions) | Dataset 2 (Student Performance) |
|--------|--------------------------------|--------------------------------|
| **Primary Task** | Predict admission probability/outcome | Predict academic performance |
| **Prediction Target** | Chance of Admit (0-1) | Final Grade (0-20) / Pass-Fail |
| **Use Case** | Admission decision support | Student success profiling |
| **Features** | Academic test scores, GPA, research | Demographics, study habits, family background |
| **Fairness Audit** | Limited sensitive attributes | Sex available for subgroup analysis |
| **Application** | "Will this applicant be admitted?" | "Will this student succeed academically?" |

**Important:** These datasets predict DIFFERENT outcomes. Dataset 1 predicts historical admission decisions. Dataset 2 predicts academic performance. They are NOT interchangeable. The system clearly separates these tasks in the UI.
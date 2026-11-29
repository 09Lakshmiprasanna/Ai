# Machine Learning-Driven Academic Admission System with Predictive Student Profiling

## Overview

An explainable, machine learning-driven academic admission decision-support system with predictive student profiling, analytics dashboards, and reproducible ML experiments.

## Problem Statement

Academic admissions involve complex, multi-factor decisions. This system uses machine learning to analyze applicant academic profiles and generate predictive insights to assist admissions personnel — as a decision-support tool, not an autonomous authority.

## Objectives

- Predict historical admission outcomes from applicant academic data
- Generate predictive student profiles
- Provide explainable AI insights (SHAP/feature importance)
- Support data-informed admission analysis
- Ensure responsible, human-reviewed decision-making

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI, SQLAlchemy |
| ML | scikit-learn, XGBoost, pandas, numpy, SHAP |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Deployment | Docker, Docker Compose |

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Frontend  │────▶│  FastAPI     │────▶│  ML Models  │
│   (React)   │     │  Backend     │     │  (XGBoost)  │
└─────────────┘     └──────┬───────┘     └─────────────┘
                           │
                           ▼
                    ┌──────────────┐
                    │   Database   │
                    │  (SQLite/PG) │
                    └──────────────┘
```

## Datasets

1. **Graduate Admissions** (Kaggle) — Predicts admission probability from GRE, TOEFL, CGPA, etc.
2. **Student Performance** (UCI) — Predicts academic performance from study habits, demographics.

## ML Models

| Model | Accuracy | F1 | ROC-AUC |
|-------|----------|-----|---------|
| XGBoost | 0.8625 | 0.8866 | 0.9078 |
| Random Forest | 0.8500 | 0.8800 | 0.9161 |
| Logistic Regression | 0.8375 | 0.8660 | 0.9197 |
| SVM | 0.8375 | 0.8660 | 0.9250 |

## Installation

```bash
# Backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# Train models
python -m ml.train

# Run backend
cd backend && uvicorn app.main:app --reload

# Frontend
cd frontend && npm install && npm run dev
```

## Docker

```bash
docker-compose up --build
```

## API Documentation

Available at `http://localhost:8000/docs` (Swagger UI).

## Testing

```bash
cd backend && pytest
```

## Responsible Use

This system is a decision-support tool. Predictions are estimates based on historical data, not guaranteed admission decisions. Human review is required for all consequential decisions. The system does not use sensitive personal characteristics as admission features.

## License

MIT
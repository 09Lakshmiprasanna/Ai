# Project Inventory

## Workspace: D:\Gayii
## Date: 2026-11-29

### Source Files

| Path | Type | Purpose | Size | Used | Issues |
|------|------|---------|------|------|--------|
| ml/train.py | Python | ML training (Dataset 1) | 3.3KB | Yes | None |
| ml/predict.py | Python | ML inference | 1.5KB | Yes | Feature mapping added |
| ml/preprocessing.py | Python | Data preprocessing (DS1) | 1.0KB | Yes | Fixed column stripping |
| ml/explainability.py | Python | Feature importance | 1.1KB | Yes | None |
| ml/config.py | Python | ML config | 0.3KB | Yes | None |
| ml/train_student.py | Python | ML training (Dataset 2) | 2.0KB | Yes | None |
| ml/preprocessing_student.py | Python | Data preprocessing (DS2) | 1.2KB | Yes | None |
| backend/app/main.py | Python | FastAPI entry | 1.0KB | Yes | Fixed router registration |
| backend/app/core/config.py | Python | Settings | 0.5KB | Yes | None |
| backend/app/core/security.py | Python | Auth utils | 0.6KB | Yes | Fixed Optional import |
| backend/app/db/database.py | Python | DB connection | 0.4KB | Yes | None |
| backend/app/models/user.py | Python | User model | 0.4KB | Yes | None |
| backend/app/models/student.py | Python | Student/Prediction models | 0.6KB | Yes | None |
| backend/app/schemas/student.py | Python | Pydantic schemas | 1.0KB | Yes | Fixed datetime type |
| backend/app/api/v1/auth.py | Python | Auth routes | 0.6KB | Yes | None |
| backend/app/api/v1/students.py | Python | Student routes | 0.6KB | Yes | None |
| backend/app/api/v1/predictions.py | Python | Prediction routes | 1.2KB | Yes | None |
| backend/app/api/v1/analytics.py | Python | Analytics routes | 0.4KB | Yes | None |
| backend/app/api/v1/models.py | Python | Model routes | 0.5KB | Yes | None |
| backend/app/api/v1/student_performance.py | Python | DS2 prediction | 0.7KB | Yes | Fixed import |
| backend/tests/test_api.py | Python | API tests | 1.2KB | Yes | 6/6 passing |
| frontend/src/App.tsx | TypeScript | Main app | 2.0KB | Yes | MVP only |
| research/BASE_PAPERS.md | Markdown | Foundational papers | 6KB | Yes | None |
| research/LITERATURE_REVIEW.md | Markdown | Literature review | 4KB | Yes | None |
| research/RESEARCH_GAP.md | Markdown | Research gap | 2KB | Yes | None |
| research/DATASET_ANALYSIS.md | Markdown | Dataset docs | 6KB | Yes | None |
| research/references.bib | BibTeX | References | 3KB | Yes | None |
| research/REFERENCES.md | Markdown | Reference links | 2KB | Yes | None |
| paper/research_paper.docx | DOCX | Research paper | - | Yes | None |
| paper/research_paper.pdf | PDF | Research paper | - | Yes | 8 pages verified |
| presentation/PROJECT_PRESENTATION.pptx | PPTX | Presentation | - | Yes | 15 slides verified |
| documentation/PROJECT_DOCUMENTATION.pdf | PDF | Documentation | - | Yes | 93 pages verified |
| README.md | Markdown | Project README | 3KB | Yes | None |
| requirements.txt | Text | Dependencies | 0.5KB | Yes | None |
| Dockerfile.backend | Docker | Backend container | 0.3KB | Yes | None |
| docker-compose.yml | YAML | Orchestration | 0.3KB | Yes | None |

### Issues Found

1. **No Git repository** - Project is not version controlled
2. **Frontend is MVP only** - Missing 9 of 10 required pages
3. **No deployment** - No live URL
4. **GitHub not uploaded** - No remote repository
5. **ML model for Dataset 2** - Only regression/classification trained, not integrated into frontend
6. **No comprehensive test suite** - Only 6 basic API tests
7. **Security**: Default SECRET_KEY in config, no .env file
8. **No ML tests** - No preprocessing or inference tests
9. **No frontend tests** - No component or E2E tests

### Dead Code / Unused Files
- backend/app/services/ - empty directory
- backend/app/ml/ - empty directory
- venv/ - virtual environment (should be gitignored)
- __pycache__/ - Python cache (should be gitignored)

### Missing Files
- .gitignore
- .env (should not be committed)
- ML test files
- Frontend test files
- E2E test files
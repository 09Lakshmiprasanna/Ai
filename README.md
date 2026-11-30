
<div align="center">

  <h1>🎓 AI-DRIVEN ACADEMIC ADMISSION SYSTEM</h1>

  <h3>Intelligent Admissions. Predictive Insights. Explainable Decisions.</h3>

  <p>
    An intelligent, machine-learning-powered academic admission platform
    designed to simplify admissions, predict student performance,
    evaluate eligibility, and support transparent institutional decisions.
  </p>

  <p>
    <a href="https://github.com/09Lakshmiprasanna/Ai">
      <img src="https://img.shields.io/badge/Project-Academic%20Admission-2563EB?style=for-the-badge" alt="Project"/>
    </a>
    <img src="https://img.shields.io/badge/Python-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/>
    <img src="https://img.shields.io/badge/Frontend-React-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React"/>
    <img src="https://img.shields.io/badge/Machine%20Learning-Scikit--Learn-orange?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="Machine Learning"/>
  </p>

  <p>
    <a href="#overview">Overview</a> •
    <a href="#features">Features</a> •
    <a href="#architecture">Architecture</a> •
    <a href="#technology-stack">Tech Stack</a> •
    <a href="#installation">Installation</a> •
    <a href="#machine-learning">Machine Learning</a> •
    <a href="#testing">Testing</a>
  </p>

  <br/>

</div>

---

<h2 id="overview">📌 Project Overview</h2>

Traditional academic admission processes often involve manual eligibility checks, disconnected application tracking, limited student performance analysis, and time-consuming document verification.

This project introduces a centralized, intelligent admission management system that combines machine learning, predictive student profiling, automated eligibility evaluation, and real-time application tracking.

The platform helps students understand their admission progress while providing institutional staff with actionable insights and transparent decision-support capabilities.

<h3>🎯 Core Objectives</h3>

<table>
  <tr>
    <td width="50%">
      <h4>🎓 Intelligent Admissions</h4>
      Evaluate applications against configurable academic eligibility criteria.
    </td>
    <td width="50%">
      <h4>📊 Predictive Analytics</h4>
      Generate student admission predictions using trained machine learning models.
    </td>
  </tr>
  <tr>
    <td>
      <h4>🔍 Explainable AI</h4>
      Provide SHAP-based explanations to understand model predictions.
    </td>
    <td>
      <h4>⚡ Real-Time Tracking</h4>
      Track application status and receive live updates.
    </td>
  </tr>
</table>

---

<h2 id="features">✨ Key Features</h2>

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🎓 Student Management</h3>
      <ul>
        <li>Secure student registration and authentication.</li>
        <li>Academic application submission.</li>
        <li>Automatic application ID generation.</li>
        <li>Duplicate application prevention.</li>
        <li>Live admission status tracking.</li>
        <li>Application history.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>🤖 Machine Learning</h3>
      <ul>
        <li>Admission probability prediction.</li>
        <li>Predictive student profiling.</li>
        <li>Performance category classification.</li>
        <li>Prediction confidence intervals.</li>
        <li>Out-of-distribution detection flags.</li>
        <li>SHAP-based model explanations.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <h3>📊 Analytics Dashboard</h3>
      <ul>
        <li>Application statistics.</li>
        <li>Admission status distributions.</li>
        <li>Department-wise breakdowns.</li>
        <li>Admission trends.</li>
        <li>Demand forecasting.</li>
      </ul>
    </td>
    <td valign="top">
      <h3>🛡️ Administration & Security</h3>
      <ul>
        <li>Role-based access control.</li>
        <li>JWT authentication.</li>
        <li>Staff application management.</li>
        <li>Document verification workflow.</li>
        <li>Audit logging.</li>
        <li>Rate limiting and safe error handling.</li>
      </ul>
    </td>
  </tr>
</table>

<h3>Additional Capabilities</h3>

- **Eligibility Engine:** Configurable programme-specific academic requirements with criterion-level explanations.
- **Merit Ranking:** Auditable merit-based ranking with explicit tie-breaking rules.
- **Course Recommendations:** Eligibility-gated recommendations based on academic marks.
- **Document Validation:** File validation, hash-based duplicate detection, and human verification.
- **Live Notifications:** WebSocket-powered application status updates.

---

<h2 id="architecture">🏗️ System Architecture</h2>

The platform follows a modular architecture separating the frontend, backend services, machine learning components, and database layer.

<div align="center">

  <h3>High-Level Architecture</h3>

  <table>
    <tr>
      <td align="center" colspan="3">
        <b>👥 Users</b><br/>
        Students &nbsp; | &nbsp; Admission Staff &nbsp; | &nbsp; Administrators
      </td>
    </tr>
    <tr>
      <td align="center" colspan="3">⬇</td>
    </tr>
    <tr>
      <td align="center" colspan="3">
        <b>💻 React Frontend</b><br/>
        TypeScript • Vite • Tailwind CSS
      </td>
    </tr>
    <tr>
      <td align="center" colspan="3">⬇ REST API / WebSockets ⬇</td>
    </tr>
    <tr>
      <td align="center" colspan="3">
        <b>⚙️ FastAPI Backend</b><br/>
        Authentication • Application Management • Eligibility Engine
      </td>
    </tr>
    <tr>
      <td align="center" colspan="3">⬇</td>
    </tr>
    <tr>
      <td align="center">
        <b>🤖 ML Engine</b><br/>
        Prediction<br/>SHAP Explanations<br/>Student Profiling
      </td>
      <td align="center">
        <b>📊 Analytics</b><br/>
        Merit Ranking<br/>Dashboards<br/>Forecasting
      </td>
      <td align="center">
        <b>📁 Document Workflow</b><br/>
        Validation<br/>Duplicate Detection<br/>Human Review
      </td>
    </tr>
    <tr>
      <td align="center" colspan="3">⬇</td>
    </tr>
    <tr>
      <td align="center" colspan="3">
        <b>🗄️ Database Layer</b><br/>
        SQLite (Development) / PostgreSQL (Supported)
      </td>
    </tr>
  </table>

</div>

---

<h2 id="technology-stack">🛠️ Technology Stack</h2>

<table>
  <thead>
    <tr>
      <th>Layer</th>
      <th>Technologies</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><b>Frontend</b></td>
      <td>React, TypeScript, Vite, Tailwind CSS</td>
    </tr>
    <tr>
      <td><b>Backend</b></td>
      <td>Python, FastAPI, SQLAlchemy</td>
    </tr>
    <tr>
      <td><b>Machine Learning</b></td>
      <td>Scikit-learn, XGBoost, SHAP</td>
    </tr>
    <tr>
      <td><b>Database</b></td>
      <td>SQLite, PostgreSQL</td>
    </tr>
    <tr>
      <td><b>Communication</b></td>
      <td>REST API, Native WebSockets</td>
    </tr>
    <tr>
      <td><b>Authentication</b></td>
      <td>JWT, Role-Based Access Control</td>
    </tr>
    <tr>
      <td><b>Testing</b></td>
      <td>Pytest, TypeScript Production Build</td>
    </tr>
    <tr>
      <td><b>Deployment Support</b></td>
      <td>Docker, Docker Compose</td>
    </tr>
  </tbody>
</table>

---

<h2 id="installation">🚀 Installation & Setup</h2>

<h3>Prerequisites</h3>

Ensure the following are installed:

- Python 3.10+
- Node.js and npm
- Git
- pip

<h3>1. Clone the Repository</h3>

```bash
git clone https://github.com/09Lakshmiprasanna/Ai.git
cd Ai
```

<h3>2. Set Up the Python Environment</h3>

<b>Windows (PowerShell)</b>

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

<b>Linux / macOS</b>

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

<h3>3. Initialize the Database and Seed Programmes</h3>

```bash
cd backend
python -m scripts.seed
```

<h3>4. Start the Backend Server</h3>

Run this from the `backend` directory:

```bash
uvicorn app.main:app --reload --port 8000
```

Backend API:

`http://localhost:8000`

Interactive API documentation:

`http://localhost:8000/docs`

<h3>5. Start the Frontend</h3>

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local frontend URL displayed by Vite.

<h3>6. Create a Staff Account</h3>

Configure the following environment variables:

```env
ADMIN_USERNAME=your_admin_username
ADMIN_EMAIL=your_admin_email
ADMIN_PASSWORD=your_secure_password
```

Then run the staff seed command from the backend directory:

```bash
python -m scripts.seed --staff
```

<b>Important:</b> Self-registration always creates a student account. Staff accounts must be created through the controlled seed process.

---

<h2 id="machine-learning">🧠 Machine Learning & Explainable AI</h2>

The system integrates a trained admission prediction model to estimate admission outcomes from historical academic data.

<h3>Model Information</h3>

<table>
  <tr>
    <th>Parameter</th>
    <th>Current Implementation</th>
  </tr>
  <tr>
    <td>Served Model</td>
    <td><code>reg_linear_regression.joblib</code></td>
  </tr>
  <tr>
    <td>R² Score</td>
    <td><b>0.8212</b></td>
  </tr>
  <tr>
    <td>Mean Absolute Error</td>
    <td><b>0.0480</b></td>
  </tr>
  <tr>
    <td>Explainability</td>
    <td>SHAP</td>
  </tr>
  <tr>
    <td>Model Configuration</td>
    <td><code>ADMISSION_MODEL</code></td>
  </tr>
</table>

<h3>Machine Learning Pipeline</h3>

1. Academic data collection.
2. Data preprocessing and feature preparation.
3. Model training and evaluation.
4. Admission prediction.
5. Prediction interval estimation.
6. SHAP-based explanation generation.
7. Predictive student profile generation.

<h3>Explainable Predictions</h3>

The platform uses SHAP explanations to identify how individual input features contribute to a prediction.

It also provides:

- Admission probability estimates.
- Performance categories.
- 80% prediction intervals based on held-out RMSE.
- Out-of-distribution flags.
- Model version information.
- Individual prediction explanations.

<blockquote>
  <b>Responsible AI Notice</b><br/><br/>
  Machine learning predictions are advisory estimates based on historical data. They are not guarantees of admission. ML probability is deliberately excluded from merit ranking. Final admission decisions must follow institutional policies and authorized human review.
</blockquote>

---

<h2 id="security">🔐 Security & Data Protection</h2>

Security is an important part of the admission workflow.

The implementation includes:

- JWT-based authentication.
- Role-based authorization and data isolation.
- Controlled staff account creation.
- Input validation.
- Application ownership checks.
- Rate limiting.
- Audit logging.
- Document validation and duplicate detection.
- Safe error handling.

---

<h2 id="testing">🧪 Testing & Quality Assurance</h2>

The project includes automated backend tests and frontend production-build validation.

<table>
  <tr>
    <th>Validation</th>
    <th>Command</th>
  </tr>
  <tr>
    <td>Backend Tests</td>
    <td><code>cd backend && pytest -q</code></td>
  </tr>
  <tr>
    <td>Frontend Build</td>
    <td><code>cd frontend && npm run build</code></td>
  </tr>
</table>

The repository's documented baseline reports:

- 46 passing backend tests.
- Strict TypeScript compilation.
- Successful production bundle validation.

Run the commands above to verify the current checkout.

---

<h2 id="project-structure">📂 Project Structure</h2>

```text
Ai/
│
├── audit/                 # Implementation audit reports
│
├── backend/               # FastAPI backend
│   ├── app/                # Application modules
│   └── scripts/            # Database seeding scripts
│
├── data/                   # Project datasets
│
├── documentation/         # Technical documentation
│
├── frontend/              # React + TypeScript application
│
├── ml/                    # Machine learning implementation
│
├── models/                # Trained model artifacts
│
├── paper/                 # Research paper materials
│
├── presentation/          # Project presentations
│
├── research/              # Research resources
│
├── Dockerfile.backend
├── docker-compose.yml
├── requirements.txt
├── README.md
│
└── PROJECT_EXECUTION_PLAN.md
```

---

<h2 id="documentation">📚 Documentation</h2>

Explore the repository's documentation for more technical details:

- [Implementation Gap Report](audit/IMPLEMENTATION_GAP_REPORT.md)
- [Final Project Audit](FINAL_PROJECT_AUDIT.md)
- [Project Execution Plan](PROJECT_EXECUTION_PLAN.md)
- [Technical Documentation](documentation/UPGRADE/)

These resources cover architecture, API references, machine learning evaluation, security, migrations, testing, limitations, and project readiness.

---

<h2 id="future-scope">🔭 Future Scope</h2>

Potential future improvements include:

- Advanced admission analytics and institutional reporting.
- Expanded predictive model evaluation.
- Additional programme configuration capabilities.
- Improved student-facing analytics.
- Enhanced document processing automation.
- Production deployment and scalability improvements.

---

<h2 id="contributing">🤝 Contributing</h2>

Contributions, suggestions, and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Test your implementation.
5. Submit a pull request with a clear description.

---

<h2 id="license">📄 License</h2>

Please check the repository for licensing information before redistributing or using this project.

---

<div align="center">

  <h2>Building Smarter Academic Admissions</h2>

  <p>
    <b>Data-Driven Insights. Explainable Predictions. Human-Centered Decisions.</b>
  </p>

  <p>
    <a href="https://github.com/09Lakshmiprasanna/Ai">
      View Repository
    </a>
  </p>

  <sub>Developed as an intelligent academic admission decision-support project.</sub>

</div>

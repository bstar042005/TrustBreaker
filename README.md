# TrustBreaker AI

### Automated GenAI Red-Teaming & Reliability Verification Platform

> **Don't just trust AI. Test it. Break it. Verify it.**

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-REST%20API-000000?style=flat-square&logo=flask&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react&logoColor=black)
![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-4-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-47A248?style=flat-square&logo=mongodb&logoColor=white)
![SymPy](https://img.shields.io/badge/SymPy-Deterministic%20Verifier-3B5526?style=flat-square)
![Vercel](https://img.shields.io/badge/Frontend-Vercel-000000?style=flat-square&logo=vercel&logoColor=white)
![Render](https://img.shields.io/badge/Backend-Render-46E3B7?style=flat-square&logo=render&logoColor=black)

---

## Live Demo

- **Frontend (Vercel):** [https://trust-breaker.vercel.app/runs](https://trust-breaker.vercel.app/runs)
- **Backend (Render):** [https://trustbreaker-backend.onrender.com](https://trustbreaker-backend.onrender.com)

> *Live frontend-to-backend benchmark execution is currently undergoing final verification.*

---

## Table of Contents

- [1. Project Overview](#1-project-overview)
- [2. Key Features](#2-key-features)
- [3. System Architecture](#3-system-architecture)
- [4. Technology Stack](#4-technology-stack)
- [5. Benchmark Dataset](#5-benchmark-dataset)
- [6. Verification Methodology](#6-verification-methodology)
- [7. Project Structure](#7-project-structure)
- [8. API Documentation](#8-api-documentation)
- [9. Installation and Local Setup](#9-installation-and-local-setup)
- [10. Environment Variables](#10-environment-variables)
- [11. Running Frontend and Backend](#11-running-frontend-and-backend)
- [12. Running Tests](#12-running-tests)
- [13. Deployment Instructions](#13-deployment-instructions)
- [14. Evaluation Results](#14-evaluation-results)
- [15. Screenshots](#15-screenshots)
- [16. Limitations](#16-limitations)
- [17. Future Improvements](#17-future-improvements)
- [18. Contributors](#18-contributors)

---

## 1. Project Overview

**TrustBreaker AI** is an automated Generative AI red-teaming and reliability verification platform. It evaluates large language models (LLMs) against curated mathematical and reasoning benchmarks, adversarial prompt variants, and an independent deterministic verification engine.

Rather than relying on subjective or LLM-as-a-judge scoring alone, TrustBreaker AI separates **model execution** from **answer verification** and **failure classification**. Every run records structured evidence—including raw model responses, execution status, verifier verdict, and failure category—enabling reproducible debugging, side-by-side model comparison, and failure replay.

### Development Status

- **Backend:** Deployed on Render with both Gemini and Groq (`qwen/qwen3.8-27b`) model configurations available.
- **Frontend:** Deployed on Vercel.
- **Database:** Benchmark dataset seeded in MongoDB Atlas.
- **Test Suites:** `90` backend tests passing; `12` frontend tests passing.
- **Pending Verification:** Final live frontend-to-backend benchmark execution is still being verified.

---

## 2. Key Features

- **Multi-Model Benchmark Execution:** Execute benchmark runs across multiple LLM providers from a unified runner.
- **Gemini & Qwen Evaluation:** Evaluate Google Gemini API models alongside Qwen 3.8 27B (`qwen/qwen3.8-27b`) via Groq API.
- **Curated Mathematics & Reasoning Benchmarks:** Structured problem templates with deterministic ground-truth answer keys.
- **Multilingual & Code-Mixed Support:** Native evaluation across **English**, **Hindi**, and **Hinglish** prompts.
- **Independent Answer Verification:** Deterministic mathematical equivalence checking powered by SymPy (`backend/app/verifiers/math_sympy.py`).
- **Adversarial Benchmark Variants:** Automated perturbation testing using base, distractor, paraphrase, and changed-number variants.
- **Model Comparison & Analytics Dashboard:** Interactive Recharts visualizations comparing model reliability, verdict distributions, and variant robustness.
- **Run History & Execution Tracking:** Persistent run metadata, per-item execution logs, and latency/status tracking.
- **Failure Classification & Exploration:** Structured categorization and filtering of model failures.
- **Failure Replay:** Re-run individual failed executions or entire runs to verify reproducibility.
- **CSV / Result Exports:** Export structured benchmark run results for offline analysis.

---

## 3. System Architecture

```mermaid
flowchart LR
    A[React Frontend] --> B[Flask REST API]
    B --> C[Benchmark Runner]
    C --> D[Gemini / Groq Model Adapters]
    D --> E[Independent SymPy Verifier]
    E --> F[Failure Classification]
    F --> G[(MongoDB Atlas)]
    G --> H[Analytics Dashboard]
    H --> A
```

---

## 4. Technology Stack

| Layer | Technology |
|---|---|
| **Frontend** | React.js (`19.x`), Tailwind CSS (`4.x`), Recharts (`3.x`), React Router |
| **Backend** | Python, Flask, Flask-CORS, Gunicorn |
| **Database** | MongoDB Atlas (`pymongo[srv]`) |
| **AI Model 1** | Google Gemini API (`google-genai`) |
| **AI Model 2** | Qwen 3.8 27B via Groq API (`qwen/qwen3.8-27b`, `groq`) |
| **Mathematical Verification** | SymPy |
| **Frontend Deployment** | Vercel |
| **Backend Deployment** | Render |

---

## 5. Benchmark Dataset

The v1 benchmark dataset (`data/benchmark_v1.json`) is generated from curated templates (`backend/benchmark/templates.py`, `backend/benchmark/build_set.py`) and seeded into MongoDB (`backend/benchmark/seed_benchmarks.py`).

| Dimension | Specification |
|---|---|
| **Total Benchmark Items** | `48` |
| **Benchmark Templates** | `6` |
| **Language Distribution** | `24` English, `12` Hindi, `12` Hinglish |
| **Adversarial Variants** | `base`, `distractor`, `paraphrase`, `changed-number` |

---

## 6. Verification Methodology

TrustBreaker AI strictly separates **verifier verdicts** (correctness of the extracted answer against the ground truth) from **execution statuses** (whether the model provider call succeeded).

### Verifier Verdicts

| Verdict | Meaning |
|---|---|
| `PASS` | Extracted response satisfies the ground-truth answer key via deterministic SymPy equivalence. |
| `FAIL` | Extracted response violates the ground-truth answer key or evaluation criteria. |
| `UNVERIFIABLE` | Correctness cannot be confidently established (e.g., no extractable final expression). |

### Execution Statuses

| Status | Meaning |
|---|---|
| `SUCCESS` | Model provider returned a valid response for verification. |
| `PROVIDER_ERROR` | API, rate-limit, or provider-side execution error (excluded from model failure-rate denominators). |

---

## 7. Project Structure

```text
TrustBreaker/
├── backend/
│   ├── app/
│   │   ├── models/          # Data models
│   │   ├── routes/          # Flask blueprints (api.py, executions.py, failures.py, health.py)
│   │   ├── services/        # Benchmark runner, execution, and failure services
│   │   ├── utils/           # Shared backend utilities
│   │   ├── verifiers/       # SymPy mathematical verifier (math_sympy.py)
│   │   └── __init__.py      # Flask app factory
│   ├── benchmark/           # Templates, dataset builder, seeder, and verifier evaluator
│   ├── tests/               # Backend unit and route tests
│   ├── config.py            # Backend configuration
│   ├── requirements.txt     # Python dependencies
│   └── run.py               # Backend entry point
├── data/
│   ├── benchmark_v1.json
│   ├── sample_item.json
│   ├── verifier_eval_results.json
│   └── verifier_eval_set.json
├── docs/
│   ├── api-contracts.md
│   ├── api-examples.md
│   ├── architecture.md
│   ├── benchmark_schema.md
│   ├── database-schema.md
│   └── project-structure.md
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── mock/
│   │   ├── pages/
│   │   ├── services/
│   │   └── utils/
│   ├── package.json
│   ├── vercel.json
│   └── vite.config.js
├── tests/                   # Verifier, template, and variant tests
├── .env.example             # Root backend environment variable template
└── README.md
```

---

## 8. API Documentation

All routes are defined across `backend/app/routes/health.py`, `backend/app/routes/api.py`, `backend/app/routes/executions.py`, and `backend/app/routes/failures.py`.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Root service status check |
| `GET` | `/api/health` | Backend health check |
| `GET` | `/api/models` | List configured AI models |
| `GET` | `/api/benchmarks` | List available benchmark items |
| `GET` | `/api/runs` | List benchmark runs |
| `POST` | `/api/runs` | Trigger a new benchmark run |
| `GET` | `/api/runs/<run_id>` | Get metadata for a specific run |
| `GET` | `/api/runs/<run_id>/results` | Get item-level results for a specific run |
| `POST` | `/api/runs/<run_id>/replay` | Replay an existing benchmark run |
| `POST` | `/api/executions/<execution_id>/replay` | Replay a single execution |
| `GET` | `/api/failures` | List classified failures |
| `GET` | `/api/failures/<failure_id>` | Get details for a specific failure |
| `GET` | `/api/analytics/summary` | Get aggregated analytics summary |
| `POST` | `/api/exports` | Export run results (e.g., CSV) |
| `GET` | `/api/verifier/evaluation` | Get verifier evaluation metrics |

---

## 9. Installation and Local Setup

### Prerequisites

- Python `3.10+`
- Node.js `18+` and `npm`
- MongoDB Atlas connection string (or local MongoDB instance)
- Google Gemini API key and Groq API key

### 1. Clone the Repository

```powershell
git clone https://github.com/bstar042005/TrustBreaker.git
cd TrustBreaker
```

### 2. Backend Setup

Create and activate a Python virtual environment from the repository root, then install dependencies from `backend/requirements.txt`:

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

**macOS / Linux:**

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

### 3. Frontend Setup

```powershell
cd frontend
npm install
```

---

## 10. Environment Variables

### Backend (`backend/.env`)

`backend/config.py` uses `python-dotenv` (`load_dotenv()`) to load environment variables. Copy `.env.example` to `backend/.env` and fill in your values:

**Windows (PowerShell):**

```powershell
Copy-Item .env.example backend\.env
```

**macOS / Linux:**

```bash
cp .env.example backend/.env
```

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | `dev-secret-key` | Flask application secret key |
| `MONGO_URI` | — | MongoDB Atlas connection string |
| `MONGO_DB` | `trustbreaker` | Target MongoDB database name |
| `GEMINI_API_KEY` | — | Google Gemini API key |
| `GROQ_API_KEY` | — | Groq API key |
| `GROQ_MODEL` | — | Groq model identifier (e.g., `qwen/qwen3.8-27b`) |

### Frontend (`frontend/.env`)

Copy `frontend/.env.example` to `frontend/.env`:

**Windows (PowerShell):**

```powershell
Copy-Item frontend\.env.example frontend\.env
```

**macOS / Linux:**

```bash
cp frontend/.env.example frontend/.env
```

| Variable | Local Development Value | Description |
|---|---|---|
| `VITE_API_BASE_URL` | `http://localhost:5000/api` | Local Flask backend API base URL (use your Render URL `https://trustbreaker-backend.onrender.com/api` only for deployed/production builds) |
| `VITE_USE_MOCK` | `false` | Set to `false` to connect to the live local or deployed backend, or `true` for demonstration mock data |

---

## 11. Running Frontend and Backend

### Local vs. Deployed URLs

| Environment | Frontend URL | Backend URL |
|---|---|---|
| **Local Development** | `http://localhost:5173` | `http://localhost:5000` |
| **Deployed (Production)** | [https://trust-breaker.vercel.app/runs](https://trust-breaker.vercel.app/runs) | [https://trustbreaker-backend.onrender.com](https://trustbreaker-backend.onrender.com) |

### Start the Backend Locally

Run from `backend/` with the virtual environment activated so `backend/.env` and `app` imports resolve cleanly:

```powershell
cd backend
python run.py
```

The Flask server starts on `http://localhost:5000`.

### Start the Frontend Locally

In a separate terminal:

```powershell
cd frontend
npm run dev
```

The Vite dev server starts on `http://localhost:5173`.

### Regenerate Benchmark Dataset & Run Verifier Evaluation

From the repository root with the virtual environment activated:

```powershell
python -m backend.benchmark.build_set
python -m backend.benchmark.eval_verifier
```

---

## 12. Running Tests

### Backend & Benchmark Tests (`90` passed)

From the repository root with the virtual environment activated:

**Windows (PowerShell):**

```powershell
$env:PYTHONPATH='.;backend'
pytest backend/tests/ tests/ -v
```

**macOS / Linux:**

```bash
PYTHONPATH=.:backend pytest backend/tests/ tests/ -v
```

### Frontend Tests, Lint & Build (`12` passed)

```powershell
cd frontend
npm test
npm run lint
npm run build
```

---

## 13. Deployment Instructions

- **Frontend (Vercel):**
  - Set **Root Directory** to `frontend`
  - Set **Build Command** to `npm run build`
  - Set **Output Directory** to `dist`
  - Configure `VITE_API_BASE_URL` and `VITE_USE_MOCK=false` in Vercel Environment Variables
  - `frontend/vercel.json` handles SPA client-side routing

- **Backend (Render):**
  - Deploy the Flask service from `backend/`
  - Configure `SECRET_KEY`, `MONGO_URI`, `MONGO_DB`, `GEMINI_API_KEY`, `GROQ_API_KEY`, and `GROQ_MODEL` in Render Environment Variables

---

## 14. Evaluation Results

### Verifier Evaluation (`data/verifier_eval_results.json`)

Evaluated against the application verifier (`backend/app/verifiers/math_sympy.py`) on the 72-item held-out evaluation set (`data/verifier_eval_set.json`).

> **Provisional Note:** Results are **provisional** because `reviewed_by` is currently `"pending"`. These metrics measure **verifier agreement** with the evaluation set—not model accuracy.

- **Overall Agreement:** `90.3%` (`65/72`)
- **Wilson 95% CI:** `81.3%–95.2%`

| Verdict | Precision | Recall | F1 Score | Support | Predicted |
|---|---|---|---|---|---|
| `PASS` | `100.0%` | `84.8%` | `91.8%` | `33` | `28` |
| `FAIL` | `82.8%` | `100.0%` | `90.6%` | `24` | `29` |
| `UNVERIFIABLE` | `86.7%` | `86.7%` | `86.7%` | `15` | `15` |

- **Disagreements:** `7` (documented across 5 known limitation categories in `docs/benchmark_schema.md`, Section 5).
- **Sampling Note:** `7` items in `data/verifier_eval_set.json` are curated stress cases targeting known weak spots rather than a uniform random sample of live model outputs.

---

## 15. Screenshots

### Benchmark Runs Dashboard
![Benchmark Runs Dashboard](docs/screenshots/runs-dashboard.png)

### Completed Benchmark Results (Gemini & Qwen)
![Completed Benchmark Results](docs/screenshots/benchmark-results.png)

### Analytics Dashboard (Verifier Accuracy)
![Analytics Dashboard](docs/screenshots/analytics-dashboard.png)

### Failure Explorer
![Failure Explorer](docs/screenshots/failure-explorer.png)

---

## 16. Limitations

- **Deterministic Scope:** v1.0 verification (`SymPy`) targets exact mathematical equivalence; responses without extractable final expressions are classified as `UNVERIFIABLE`.
- **Provider Errors:** Rate limits or transient provider outages are recorded under `PROVIDER_ERROR` and excluded from model failure-rate denominators.
- **Provisional Verifier Evaluation:** The 72-item verifier evaluation set currently has `reviewed_by: "pending"`.
- **Live E2E Verification:** Final live frontend-to-backend benchmark execution is still being verified.

---

## 17. Future Improvements

- Complete human review (`reviewed_by`) of the 72-item verifier evaluation set.
- Finalize live frontend-to-backend benchmark execution verification and publish live model-comparison results.
- Expand benchmark templates and adversarial variant coverage beyond mathematics.
- Add support for additional LLM providers and custom evaluation rubrics.

---

## 18. Contributors

- [reocodes-51](https://github.com/reocodes-51)
- [bstar042005](https://github.com/bstar042005)
- [megha1807](https://github.com/megha1807)

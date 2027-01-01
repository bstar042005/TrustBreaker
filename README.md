
# TrustBreaker AI
### Automated GenAI Red-Teaming & Reliability Verification Platform

> Don't just trust AI. Test it. Break it. Verify it.

## About the Project

TrustBreaker AI is a platform designed to test the reliability of Generative AI models by identifying, verifying, and documenting their failures.

It evaluates real AI models using curated benchmarks, controlled adversarial prompts, and independent verification techniques.

The platform helps users understand not only whether an AI model gives an incorrect answer, but also why it failed and how that failure can be reproduced.

## Core Features

- AI model testing using Google Gemini and Qwen 3.8 27B (via Groq).
- Curated mathematics and reasoning benchmarks.
- Independent answer verification.
- Adversarial prompt generation.
- Model performance comparison.
- Failure classification and evidence storage.
- Interactive analytics dashboard.
- Failure replay and result export.
- Hinglish and Indian-context evaluation.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js |
| Styling | Tailwind CSS |
| Backend | Python, Flask |
| Database | MongoDB |
| AI Model 1 | Google Gemini API |
| AI Model 2 | Groq API (Qwen 3.8 27B) |
| Mathematical Verification | SymPy |
| Charts | Recharts |
| Deployment | Vercel and Render |

## Project Architecture

React Frontend
       |
       v
Flask REST API
       |
       v
Benchmark Manager
       |
       v
AI Model Adapters
       |
       v
Independent Verification Engine
       |
       v
Failure Classification
       |
       v
MongoDB
       |
       v
Analytics Dashboard

## Verification Outcomes

- PASS: Response satisfies the answer key.
- FAIL: Response violates the answer key or evaluation criteria.
- PARTIAL: Response is partially correct.
- UNVERIFIABLE: Correctness cannot be confidently established.
- PROVIDER_ERROR: API or provider-side execution error (kept separate from verifier outcomes).

## Development Status

Backend REST API, MongoDB seeder, Gemini/Groq adapters, deterministic SymPy verifier, failure replay, multilingual/adversarial benchmark (`data/benchmark_v1.json`), held-out verifier evaluation (`data/verifier_eval_results.json`), and frontend dashboard are all implemented on `main` (**102 automated tests passing**: 90 Python + 12 frontend, 0 lint errors). Live deployment URLs, screenshots, and full model-comparison runs are the final submission step.

## Local Setup & Reproduction

### 1. Frontend (`frontend/`)

```bash
cd frontend
cp .env.example .env   # Set VITE_USE_MOCK=false and VITE_API_BASE_URL when connecting to live backend
npm install
npm run dev
```

Run frontend tests, lint, and production build:

```bash
cd frontend
npm test
npm run lint
npm run build
```

### 2. Backend & Benchmark (`backend/`, `data/`, `tests/`)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt
```

Run the full test suite:

**macOS / Linux:**

```bash
PYTHONPATH=.:backend pytest backend/tests/ tests/ -v
```

**Windows (PowerShell):**

```powershell
$env:PYTHONPATH='.;backend'
pytest backend/tests/ tests/ -v
```

Regenerate the benchmark dataset and run the verifier evaluation:

```bash
python -m backend.benchmark.build_set
python -m backend.benchmark.eval_verifier
```

Seed MongoDB and start the Flask backend (copy `.env.example` to `.env` first):

**macOS / Linux:**

```bash
PYTHONPATH=.:backend python -m backend.benchmark.seed_benchmarks
PYTHONPATH=.:backend python backend/run.py
```

**Windows (PowerShell):**

```powershell
$env:PYTHONPATH='.;backend'
python -m backend.benchmark.seed_benchmarks
python backend/run.py
```

### 3. Environment Variables

- **Backend (`.env.example`):** `SECRET_KEY`, `MONGO_URI`, `MONGO_DB`, `GEMINI_API_KEY`, `GROQ_API_KEY`, `GROQ_MODEL`
- **Frontend (`frontend/.env.example`):**
  - `VITE_API_BASE_URL`: Flask backend API base URL (e.g. `http://localhost:5000/api` or your Render URL)
  - `VITE_USE_MOCK`: Set to `true` for clearly labelled demonstration mock data, or `false` for live backend APIs

### 4. Deployment

- **Frontend (Vercel):** Set Root Directory to `frontend`, Build Command to `npm run build`, Output Directory to `dist`, and configure `VITE_API_BASE_URL` + `VITE_USE_MOCK=false` in Vercel Environment Variables. `frontend/vercel.json` handles SPA client-side routing.
- **Backend (Render):** Deploy the Flask service from `backend/` with MongoDB, Gemini, and Groq environment variables configured.

## Measured Results & Screenshots

### Verifier Evaluation (`data/verifier_eval_results.json`, TB-10)

Evaluated against the application verifier (`backend/app/verifiers/math_sympy.py`) on the 72-item held-out evaluation set (`data/verifier_eval_set.json`, currently `reviewed_by: "pending"` — **provisional** agreement):

- **Overall agreement:** **90.3%** (`65/72`, Wilson 95% CI: `81.3%–95.2%`)
- **`PASS`:** P = `100.0%`, R = `84.8%`, F1 = `91.8%` (support 33, predicted 28)
- **`FAIL`:** P = `82.8%`, R = `100.0%`, F1 = `90.6%` (support 24, predicted 29)
- **`UNVERIFIABLE`:** P = `86.7%`, R = `86.7%`, F1 = `86.7%` (support 15, predicted 15)
- **Disagreements:** 7 (see Section 5 of `docs/benchmark_schema.md` for all 5 known limitation categories)

*Sampling note: 7 items in `data/verifier_eval_set.json` are curated stress cases targeting known weak spots rather than a uniform random sample of live model outputs.*

*(Live model-comparison metrics and dashboard screenshots will be added after final Render/Vercel deployment.)*

## Limitations

- v1.0 deterministic verification (`SymPy`) targets exact mathematical equivalence; responses without extractable final expressions are reported separately as `UNVERIFIABLE`.
- Provider rate limits or transient outages are tracked under `execution_status: PROVIDER_ERROR` and excluded from model failure-rate denominators.

## Project Goals

Build a reproducible GenAI evaluation platform that measures observed model performance and independently evaluates the reliability of its verification methods.

## Important Note

All reported performance metrics will be based on actual benchmark executions. No fabricated results will be presented.


# TrustBreaker AI
### Automated GenAI Red-Teaming & Reliability Verification Platform

> Don't just trust AI. Test it. Break it. Verify it.

## About the Project

TrustBreaker AI is a platform designed to test the reliability of Generative AI models by identifying, verifying, and documenting their failures.

It evaluates real AI models using curated benchmarks, controlled adversarial prompts, and independent verification techniques.

The platform helps users understand not only whether an AI model gives an incorrect answer, but also why it failed and how that failure can be reproduced.

## Core Features

- AI model testing using Gemini and Llama.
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
| AI Model 2 | Groq API (Llama) |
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

Frontend dashboard, statistics engine, and API contracts are implemented. Live end-to-end integration and final measured results are documented once backend deployment is complete.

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

### 2. Environment Variables (`frontend/.env.example`)

- `VITE_API_BASE_URL`: Flask backend API base URL (e.g. `http://localhost:5000/api` or your Render URL)
- `VITE_USE_MOCK`: Set to `true` for clearly labelled demonstration mock data, or `false` for live backend APIs

### 3. Deployment

- **Frontend (Vercel):** Set Root Directory to `frontend`, Build Command to `npm run build`, Output Directory to `dist`, and configure `VITE_API_BASE_URL` + `VITE_USE_MOCK=false` in Vercel Environment Variables. `frontend/vercel.json` handles SPA client-side routing.
- **Backend (Render):** Deploy the Flask service from `backend/` with MongoDB, Gemini, and Groq environment variables configured.

## Measured Results & Screenshots

*(To be populated with actual measured benchmark results, Wilson 95% confidence intervals, and live dashboard screenshots after end-to-end execution. No mock numbers are reported as real results.)*

## Limitations

- v1.0 deterministic verification (`SymPy`) targets exact mathematical equivalence; responses without extractable final expressions are reported separately as `UNVERIFIABLE`.
- Provider rate limits or transient outages are tracked under `execution_status: PROVIDER_ERROR` and excluded from model failure-rate denominators.

## Project Goals

Build a reproducible GenAI evaluation platform that measures observed model performance and independently evaluates the reliability of its verification methods.

## Important Note

All reported performance metrics will be based on actual benchmark executions. No fabricated results will be presented.

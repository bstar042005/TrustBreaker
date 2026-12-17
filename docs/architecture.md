
# TrustBreaker AI – System Architecture

## 1. Overview

TrustBreaker AI follows a modular client-server architecture.

## 2. Frontend Layer
- React.js
- Tailwind CSS
- Recharts
- Communicates with Flask through REST APIs.

## 3. Backend Layer
- Python
- Flask REST API
- Request validation
- Test orchestration
- Result management

## 4. Benchmark Manager
- Loads fixed benchmark questions.
- Maintains expected answers and rubrics.
- Supports category and difficulty filters.
- Manages benchmark versions.

## 5. Model Integration Layer
- Google Gemini API
- Groq API serving Llama-family models
- Common model adapter interface.

## 6. Verification Engine
- SymPy for mathematical verification.
- Answer-key verification for reasoning.
- Evidence-based factual verification.
- Isolated unit-test execution for coding tasks.

## 7. Failure Classification
Possible outcomes:
- PASS
- FAIL
- PARTIAL
- UNVERIFIED
- PROVIDER_ERROR

## 8. Database Layer

MongoDB collections:
- benchmark_items
- test_runs
- test_executions
- verifier_results
- failure_records
- adversarial_variants
- verifier_eval_items

## 9. Data Flow

React Frontend
→ Flask API
→ Benchmark Manager
→ Model Adapter
→ AI Model
→ Verification Engine
→ Failure Classifier
→ MongoDB
→ Analytics Dashboard

## 10. Security
- API keys remain on the backend.
- Expected answers are never exposed to model requests.
- Untrusted code is never executed directly on the web server.
- Only necessary evaluation data is stored.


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
- UNVERIFIED: Correctness cannot be confidently established.
- PROVIDER_ERROR: API or provider-side error.

## Development Status

Project initialization and architecture planning.

## Project Goals

Build a reproducible GenAI evaluation platform that measures observed model performance and independently evaluates the reliability of its verification methods.

## Important Note

All reported performance metrics will be based on actual benchmark executions. No fabricated results will be presented.

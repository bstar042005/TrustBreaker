# TrustBreaker AI – API Contracts

Base URL: `/api`

## 1. Health Check

**GET** `/health`

Purpose: Check whether the backend is running.

Response:
```json
{
  "status": "success",
  "message": "TrustBreaker API is running"
}
```

## 2. Get Available Models

**GET** `/models`

Purpose: Get the AI models supported by the platform.

Response:
```json
{
  "models": [
    {
      "id": "gemini",
      "name": "Google Gemini",
      "provider": "Google"
    },
    {
      "id": "qwen",
      "name": "Qwen (Groq)",
      "provider": "Groq"
    }
  ]
}
```

## 3. Get Benchmarks

**GET** `/benchmarks`

Purpose: Retrieve available benchmark questions.

## 4. Start a Test Run

**POST** `/runs`

Request:
```json
{
  "models": ["gemini", "qwen"],
  "item_ids": ["benchmark_001", "benchmark_002"]
}
```

Purpose: Start testing selected models against selected questions.

Response:
```json
{
  "run_id": "run_001",
  "status": "started"
}
```

## 5. Get Run Details

**GET** `/runs/{run_id}`

Purpose: Retrieve the status and details of a test run.

## 6. Get Run Results

**GET** `/runs/{run_id}/results`

Purpose: Retrieve model responses and verification outcomes.

## 7. Replay a Test Run

**POST** `/runs/{run_id}/replay`

Purpose: Repeat a previous test using its saved prompts and configuration.

## 8. Get Failure Records

**GET** `/failures`

Purpose: Retrieve recorded model failures.

## 9. Get Failure Details

**GET** `/failures/{failure_id}`

Purpose: Retrieve the complete details of a specific failure.

## 10. Get Analytics Summary

**GET** `/analytics/summary`

Purpose: Retrieve aggregate testing statistics.

## 11. Verifier Evaluation

**GET** `/verifier/evaluation`

Purpose: Retrieve confusion matrix and precision/recall/F1 from human-labelled verifier evaluation.

## 12. Export Results

**POST** `/exports`

Purpose: Export test results and failure records.

## 13. Standard Outcome Labels

- PASS
- FAIL
- PARTIAL
- UNVERIFIABLE
- PROVIDER_ERROR (separate execution status, not a verifier outcome)

## 14. General API Rules

- Use JSON for request and response bodies.
- Return appropriate HTTP status codes.
- Validate incoming request data.
- Handle provider errors separately.
- Store test runs and results in MongoDB.

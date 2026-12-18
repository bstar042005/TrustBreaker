# TrustBreaker AI – API Request/Response Examples (TB-02)

Status: DRAFT from frontend side, pending backend review.
Companion to `docs/api-contracts.md`. Routes, outcome labels and field names follow that file and `docs/database-schema.md`.
All examples are illustrative samples, not real results.

## Conventions

- Base URL: `/api`. JSON only. Field names are `snake_case`.
- IDs are strings. Mongo `_id` is returned as a string in a field named `<thing>_id` (e.g. `run_id`).
- Timestamps are ISO 8601 UTC strings.
- Verifier outcome (`outcome`): `PASS`, `FAIL`, `PARTIAL`, `UNVERIFIED`.
- Execution status (`execution_status`): `completed` or `PROVIDER_ERROR`. This is separate from the verifier outcome.
  A `PROVIDER_ERROR` execution has no verifier outcome (`outcome: null`).
- Run status (`run_status`): `started`, `running`, `completed`, `failed`.
- Language codes: `en`, `hi`, `hinglish`.

## Error format (all endpoints)

```json
{
  "error": {
    "code": "RUN_NOT_FOUND",
    "message": "No run with id run_999",
    "details": {}
  }
}
```

Codes: `VALIDATION_ERROR` (400), `RUN_NOT_FOUND` / `FAILURE_NOT_FOUND` (404), `INTERNAL_ERROR` (500).

## Pagination (list endpoints)

Query: `?page=1&page_size=50`. Response includes:

```json
{ "page": 1, "page_size": 50, "total": 120 }
```

## 1. GET /health

```json
{ "status": "success", "message": "TrustBreaker API is running" }
```

## 2. GET /models

```json
{
  "models": [
    { "id": "gemini", "name": "Google Gemini", "provider": "Google" },
    { "id": "llama", "name": "Llama", "provider": "Groq" }
  ]
}
```

## 3. GET /benchmarks

Query filters: `category`, `difficulty`, `language`, `benchmark_version`.
The expected answer is NOT returned to the frontend by default.

```json
{
  "items": [
    {
      "benchmark_id": "benchmark_001",
      "question": "Solve for x: 2x + 3 = 11",
      "category": "maths",
      "difficulty": "easy",
      "language": "en",
      "benchmark_version": "benchmark_v1",
      "variants": [
        { "variant_id": "var_001", "variation_type": "paraphrase" }
      ]
    }
  ],
  "page": 1, "page_size": 50, "total": 1
}
```

## 4. POST /runs

Request:

```json
{
  "models": ["gemini", "llama"],
  "benchmark_ids": ["benchmark_001", "benchmark_002"]
}
```

Response (202):

```json
{ "run_id": "run_001", "status": "started" }
```

## 5. GET /runs/{run_id}

The frontend polls this every few seconds while `run_status` is `started` or `running`.

```json
{
  "run_id": "run_001",
  "selected_models": ["gemini", "llama"],
  "benchmark_ids": ["benchmark_001", "benchmark_002"],
  "total_questions": 2,
  "total_executions": 4,
  "completed_executions": 4,
  "run_status": "completed",
  "started_at": "2026-12-20T10:00:00Z",
  "completed_at": "2026-12-20T10:02:10Z",
  "replay_of": null
}
```

## 6. GET /runs/{run_id}/results

Query filters: `model`, `language`, `variation_type`, `outcome`, `execution_status`.

```json
{
  "results": [
    {
      "execution_id": "exec_001",
      "run_id": "run_001",
      "benchmark_id": "benchmark_001",
      "variant_id": null,
      "variation_type": "base",
      "category": "maths",
      "language": "en",
      "model_name": "gemini",
      "provider": "Google",
      "prompt": "Solve for x: 2x + 3 = 11",
      "model_response": "x = 4",
      "execution_status": "completed",
      "verifier_method": "sympy",
      "expected_answer": "4",
      "actual_answer": "4",
      "outcome": "PASS",
      "explanation": "Extracted answer equals expected answer.",
      "timestamp": "2026-12-20T10:00:30Z"
    },
    {
      "execution_id": "exec_002",
      "run_id": "run_001",
      "benchmark_id": "benchmark_001",
      "variant_id": null,
      "variation_type": "base",
      "category": "maths",
      "language": "en",
      "model_name": "llama",
      "provider": "Groq",
      "prompt": "Solve for x: 2x + 3 = 11",
      "model_response": null,
      "execution_status": "PROVIDER_ERROR",
      "verifier_method": null,
      "expected_answer": "4",
      "actual_answer": null,
      "outcome": null,
      "explanation": "Rate limit exceeded (429).",
      "timestamp": "2026-12-20T10:00:35Z"
    }
  ],
  "page": 1, "page_size": 50, "total": 2
}
```

## 7. POST /runs/{run_id}/replay

Request (body optional):

```json
{ "models": ["gemini"], "execution_ids": ["exec_001"] }
```

If the body is empty, the whole run is replayed. Replay creates a NEW run. The original is never changed.

Response (202):

```json
{ "run_id": "run_002", "status": "started", "replay_of": "run_001" }
```

## 8. GET /failures

Query filters: `model`, `language`, `variation_type`, `benchmark_id`, `page`, `page_size`.

```json
{
  "failures": [
    {
      "failure_id": "fail_001",
      "execution_id": "exec_010",
      "benchmark_id": "benchmark_003",
      "model_name": "llama",
      "language": "hi",
      "variation_type": "distractor",
      "failure_reason": "Extracted answer 10 does not match expected answer 12.",
      "outcome": "FAIL",
      "timestamp": "2026-12-20T10:01:12Z"
    }
  ],
  "page": 1, "page_size": 50, "total": 1
}
```

## 9. GET /failures/{failure_id}

```json
{
  "failure_id": "fail_001",
  "execution_id": "exec_010",
  "run_id": "run_001",
  "benchmark_id": "benchmark_003",
  "model_name": "llama",
  "language": "hi",
  "variation_type": "distractor",
  "prompt": "...",
  "model_response": "...",
  "expected_answer": "12",
  "actual_answer": "10",
  "failure_reason": "Extracted answer 10 does not match expected answer 12.",
  "verifier_method": "sympy",
  "outcome": "FAIL",
  "replays": [
    { "run_id": "run_002", "outcome": "FAIL" }
  ],
  "timestamp": "2026-12-20T10:01:12Z"
}
```

## 10. GET /analytics/summary

Query filters: `run_id` (optional, default all runs), `model`, `language`, `variation_type`.

The backend returns RAW COUNTS only. The frontend computes rates and Wilson 95% intervals
(see `frontend/src/utils/stats.js`) so the maths lives in one place.

Denominator rule:
- `verified_total` = PASS + FAIL + PARTIAL
- Failure rate = FAIL / verified_total (PARTIAL is shown as its own count)
- UNVERIFIED and PROVIDER_ERROR are reported separately and are never part of the failure rate.

```json
{
  "run_id": "run_001",
  "groups": [
    {
      "model_name": "gemini",
      "language": "en",
      "variation_type": "base",
      "pass": 40,
      "fail": 8,
      "partial": 2,
      "unverified": 3,
      "provider_error": 1,
      "verified_total": 50
    }
  ],
  "language_consistency": [
    {
      "model_name": "gemini",
      "paired_items": 30,
      "flipped_items": 4
    }
  ]
}
```

`flipped_items` = items where the same question is PASS in one language and FAIL in another.
`paired_items` = items with a verified outcome in at least two languages.

## 11. POST /exports

Request:

```json
{
  "format": "csv",
  "scope": "results",
  "run_id": "run_001"
}
```

`format`: `csv` or `json`. `scope`: `results` or `failures`.
Response: the file as a download (`Content-Disposition: attachment`).

## 12. Verifier accuracy (needed for the Verifier Accuracy page)

Not in `api-contracts.md` yet. Proposed: **GET /verifier/evaluation**

```json
{
  "labelled_items": 80,
  "confusion_matrix": {
    "labels": ["PASS", "FAIL", "PARTIAL", "UNVERIFIED"],
    "matrix": [[30, 1, 0, 0], [2, 25, 0, 0], [0, 1, 3, 0], [0, 0, 0, 18]]
  },
  "per_class": [
    { "label": "FAIL", "precision": 0.96, "recall": 0.93, "f1": 0.94 }
  ]
}
```

## Open questions for backend (Person 2) and benchmark (Person 1)

1. Is the `outcome` + `execution_status` split above fine for you?
2. Can `/runs/{id}/results` include `language` and `variation_type` (joined from `benchmark_items` and `adversarial_variants`)?
3. Backend returns counts and frontend computes Wilson intervals. OK?
4. Is PARTIAL counted outside the failure rate (proposal above)?
5. Add `GET /verifier/evaluation`?
6. `database-schema.md` says ODM is Mongoose, but the backend is Python/Flask. Mongoose is a Node.js library. Should this become PyMongo or MongoEngine?
7. Pagination with `page` and `page_size` OK?

# TrustBreaker AI – API Request/Response Examples (TB-02)

Status: Aligned with backend and benchmark/verifier review comments.
Companion to `docs/api-contracts.md`. Routes, outcome labels and field names follow `docs/benchmark_schema.md` and `docs/database-schema.md`.
All examples are illustrative samples, not real results.

## Conventions

- Base URL: `/api`. JSON only. Field names are `snake_case`.
- IDs are strings. Mongo `_id` is returned as a string in a field named `<thing>_id` (e.g. `run_id`, `item_id`).
- Timestamps are ISO 8601 UTC strings.
- Verifier outcome (`outcome`): `PASS`, `FAIL`, `PARTIAL`, `UNVERIFIABLE`.
  (`PARTIAL` is supported in the API contract for future verifiers; v1.0 `math_sympy.py` emits `PASS`, `FAIL`, or `UNVERIFIABLE`.)
- Execution status (`execution_status`): `completed` or `PROVIDER_ERROR`. This is separate from the verifier outcome.
  A `PROVIDER_ERROR` execution has no verifier outcome (`outcome: null`).
- Run status (`run_status`): `started`, `running`, `completed`, `failed`.
- Language codes: `en`, `hi`, `hinglish`.
- Standardized benchmark fields: `item_id`, `prompt`, `variant_type` (matching `docs/benchmark_schema.md` and `data/benchmark_v1.json`).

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

Matches the existing Flask backend health response (confirm exact keys with backend PR):

```json
{ "status": "ok", "service": "trustbreaker-backend" }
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
      "item_id": "benchmark_001",
      "prompt": "Solve for x: 2x + 3 = 11",
      "category": "maths",
      "difficulty": "easy",
      "language": "en",
      "benchmark_version": "benchmark_v1",
      "variants": [
        { "variant_id": "var_001", "variant_type": "paraphrase" }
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
  "item_ids": ["benchmark_001", "benchmark_002"]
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
  "item_ids": ["benchmark_001", "benchmark_002"],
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

Query filters: `model`, `language`, `variant_type`, `outcome`, `execution_status`.

```json
{
  "results": [
    {
      "execution_id": "exec_001",
      "run_id": "run_001",
      "item_id": "benchmark_001",
      "variant_id": null,
      "variant_type": "base",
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
      "item_id": "benchmark_001",
      "variant_id": null,
      "variant_type": "base",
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

Query filters: `model`, `language`, `variant_type`, `item_id`, `page`, `page_size`.

```json
{
  "failures": [
    {
      "failure_id": "fail_001",
      "execution_id": "exec_010",
      "item_id": "benchmark_003",
      "model_name": "llama",
      "language": "hi",
      "variant_type": "distractor",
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
  "item_id": "benchmark_003",
  "model_name": "llama",
  "language": "hi",
  "variant_type": "distractor",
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

Query filters: `run_id` (optional, default all runs), `model`, `language`, `variant_type`.

The backend returns RAW COUNTS only. The frontend computes rates and Wilson 95% intervals
(see `frontend/src/utils/stats.js`) so the maths lives in one place.

Denominator rule:
- `verified_total` = PASS + FAIL + PARTIAL
- Failure rate = FAIL / verified_total (PARTIAL is shown as its own count, outside the failure rate)
- UNVERIFIABLE and PROVIDER_ERROR are reported separately and are never part of the failure rate.

```json
{
  "run_id": "run_001",
  "groups": [
    {
      "model_name": "gemini",
      "language": "en",
      "variant_type": "base",
      "pass": 40,
      "fail": 8,
      "partial": 2,
      "unverifiable": 3,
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

## 12. GET /verifier/evaluation

```json
{
  "labelled_items": 80,
  "confusion_matrix": {
    "labels": ["PASS", "FAIL", "PARTIAL", "UNVERIFIABLE"],
    "matrix": [[30, 1, 0, 0], [2, 25, 0, 0], [0, 1, 3, 0], [0, 0, 0, 18]]
  },
  "per_class": [
    { "label": "FAIL", "precision": 0.96, "recall": 0.93, "f1": 0.94 }
  ]
}
```

## Resolved Decisions (TB-02 Review)

1. `outcome` + `execution_status` split: **Agreed**.
2. `language` and `variant_type` included on `/runs/{id}/results`: **Agreed**.
3. Backend returns raw counts; frontend computes Wilson 95% intervals: **Agreed**.
4. `PARTIAL` kept in contract outside failure-rate denominator (v1.0 `math_sympy.py` emits `PASS`, `FAIL`, `UNVERIFIABLE`): **Agreed**.
5. Outcome labels standardized to `PASS`, `FAIL`, `PARTIAL`, `UNVERIFIABLE` (replacing `UNVERIFIED`).
6. Field names standardized to `item_id`, `prompt`, `variant_type` across benchmark, backend, and frontend.
7. `GET /verifier/evaluation` added to API contract.
8. `docs/database-schema.md` updated from Mongoose to PyMongo.
9. Pagination with `page` and `page_size`: **Agreed**.

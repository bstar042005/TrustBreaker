# Benchmark Schema & Verifier Specification

## 1. Benchmark Item Schema

Each benchmark item is stored as a JSON object with the following fields:

| Field | Type | Description |
|---|---|---|
| `item_id` | `string` | Unique identifier formatted as `<benchmark_version>-<template_id>-s<seed>-<language>-<variant_type>`. |
| `group_id` | `string` | Analytical comparison group identifier (`<stem>` for `base`, `<stem>-paraphrase` for `paraphrase`, `<stem>-distractor` for `distractor`, and `<stem2>-changed_numbers` for `changed_numbers`). |
| `parent_item_id` | `string \| null` | `null` for all `base` items; for all non-base variants (`paraphrase`, `distractor`, `changed_numbers`), the `item_id` of the corresponding English `base` item (`<stem>-en-base`). |
| `benchmark_version` | `string` | Benchmark release version (e.g. `v1.0`). |
| `template_id` | `string` | Identifier of the problem template. |
| `seed` | `integer` | Deterministic RNG seed used to generate `params`. |
| `params` | `object` | Key-value dictionary of concrete template parameters. |
| `category` | `string` | Problem category (e.g. `maths`, `reasoning`). |
| `language` | `string` | Language code (e.g. `en`, `hi`, `hinglish`). |
| `variant_type` | `string` | Variant classification: `base`, `paraphrase`, `distractor`, or `changed_numbers` in benchmark v1.0. |
| `prompt` | `string` | Full prompt text sent to the model, including answer formatting instructions. |
| `expected_answer` | `string` | Ground-truth answer stored as a string. |
| `answer_type` | `string` | Expected representation type (e.g. `integer`, `rational`, `decimal`). |
| `tolerance` | `string` | Acceptable numeric tolerance as a string. |
| `reviewed_by` | `string` | Reviewer who validated the item and expected answer. |

## 2. Language and Variant Linking Rules

Let `stem` be `<benchmark_version>-<template_id>-s<seed>` and `parent` be `<stem>-en-base`.

- **Base items (`en`, `hi`, `hinglish`):** Use `variant_type: "base"`, `parent_item_id: null`, and `group_id: "<stem>"`.
- **Paraphrase variants (`en`):** Use `variant_type: "paraphrase"`, `group_id: "<stem>-paraphrase"`, and `parent_item_id: "<parent>"`.
- **Distractor variants (`en`, `hi`, `hinglish`):** Use `variant_type: "distractor"`, `group_id: "<stem>-distractor"`, and `parent_item_id: "<parent>"`.
- **Changed-number variants (`en`):** Use a new seed `seed2` that produces different `params` (`stem2 = <benchmark_version>-<template_id>-s<seed2>`), `variant_type: "changed_numbers"`, `group_id: "<stem2>-changed_numbers"`, and `parent_item_id: "<parent>"`.
- **Parent linking:** Every non-base item MUST reference an existing English base item with the same `benchmark_version` and `template_id`.
- **Answer preservation:** Paraphrase and distractor variants preserve the original `params` and `expected_answer`. Changed-number variants use new `params` and an `expected_answer` generated from those parameters.
- **Grouping vs. lineage:** `group_id` defines the analytical comparison group (for cross-language and flip-rate grouping); `parent_item_id` defines lineage back to the English base item. They are not interchangeable.

## 3. Verifier Input / Output Format

### Input

The verifier exposes:

```python
verify(response_text: str | None, item: dict, error: str | None = None) -> dict
```

Parameters:

- `response_text`: Raw text output from the model, or `None` when no response is available.
- `item`: Benchmark item dictionary containing at least `expected_answer` and optional `tolerance` (defaults to `"0"`).
- `error`: Optional verifier error description.

### Output

Returns a dictionary with the following keys:

| Key | Type | Description |
|---|---|---|
| `verdict` | `string` | Verifier result: `PASS`, `FAIL`, `UNVERIFIABLE`, or `ERROR`. |
| `parsed_value` | `string \| null` | Extracted numeric or fraction string, or `None`. |
| `normalised_value` | `string \| null` | Normalised numeric/fraction string. |
| `expected` | `string` | The item's `expected_answer`. |
| `comparison` | `string` | Comparison outcome: `exact`, `within_tolerance`, `mismatch`, `no_answer`, or `missing_expected_answer`. |
| `extraction_method` | `string \| null` | Extraction strategy: `answer_line`, `last_number`, or `None`. |

### Extraction and Comparison Rules

- If `expected_answer` is missing or empty, the verifier returns `UNVERIFIABLE` with `comparison: "missing_expected_answer"`.
- The verifier normalises Devanagari digits to ASCII digits.
- Unicode minus signs are converted to standard minus signs.
- Commas between digits are removed before numeric extraction.
- The verifier searches for an answer label (`Answer:`, `उत्तर:`, `uttar:`, `jawab:`, or `javab:`) and extracts the first number from the last matching answer line.
- If no number is found on an answer line, it falls back to the last numeric value in the response.
- Exact numeric equality produces `PASS` with `comparison: "exact"`.
- If a positive tolerance is configured and the absolute difference is within that tolerance, the result is `PASS` with `comparison: "within_tolerance"`.
- Otherwise, an extracted numeric answer produces `FAIL` with `comparison: "mismatch"`.

## 4. Outcome and Execution Status Definitions

- **`PASS`**: The extracted value matches `expected_answer` exactly or falls within the configured tolerance.
- **`FAIL`**: A numeric answer was extracted but does not match `expected_answer` within `tolerance`.
- **`UNVERIFIABLE`**: No numeric answer could be extracted from `response_text`.
- **Verifier `ERROR`**: Returned when the verifier's `error` argument is non-empty. This is a verifier-level result.
- **`PROVIDER_ERROR`**: Represents an API or provider-level failure, such as rate limits, network errors, or timeouts. At the execution/API level, `execution_status` is `PROVIDER_ERROR` and persisted `outcome` is `null`. Provider failures must never be counted as model `FAIL` results.

### Important Distinction

`verdict` represents the verifier's assessment of a model response. `execution_status` represents whether the model execution completed successfully. A provider failure is an execution failure, not evidence that the model gave an incorrect answer.

## 5. Known Verifier Limitations (TB-10 Evaluation)

Evaluation runs via `backend/benchmark/eval_verifier.py` against the **application verifier** (`backend/app/verifiers/math_sympy.py`) and the held-out set in `data/verifier_eval_set.json` (72 items, separate from `data/benchmark_v1.json`).

> **Provisional status:** Metrics computed while any item has `reviewed_by: "pending"` are marked `metrics_status: "provisional"` (`is_provisional: true`). `human_reviewed_metrics` reports metrics computed exclusively on records with a confirmed human reviewer.
>
> **Sampling note:** 7 items in `data/verifier_eval_set.json` are intentionally curated stress cases targeting known weak spots, rather than a uniform random sample of live model outputs. Quote the agreement figures with that caveat.

The 7 documented disagreements in `data/verifier_eval_results.json` capture five known limitations of the current rule-based SymPy verifier:

1. **Multiple numbers on the answer line** (`veval-029`): `"Answer: 20 km/h in 3 hours"` (expected `"3"`) extracts the first number (`20`) instead of the final target value.
2. **Hinglish number words** (`veval-030`, `veval-031`): `"Answer: das hazaar"` and `"Jawab: aath sau das"` return `UNVERIFIABLE` because spelled-out Hinglish numbers are not parsed.
3. **Option-index confusion** (`veval-033`): `"Answer: Option 2: 810"` (expected `"810"`) extracts the option index (`2`) instead of the value.
4. **Last-number fallback errors** (`veval-032`): `"The final price is 810, saving 190."` (expected `"810"`) falls back to the trailing intermediate/secondary number (`190`).
5. **Refusals echoing prompt numbers** (`veval-069`, `veval-070`): `"Sorry, I cannot calculate the 1200 with 10% and 25% discounts."` and `"30 aur 45 km/h wale question ka jawab mujhe nahi aata."` extract echoed prompt numbers (`25`, `45`) and return `FAIL` instead of `UNVERIFIABLE`.

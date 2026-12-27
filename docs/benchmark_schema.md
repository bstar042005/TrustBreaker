# Benchmark Schema & Verifier Specification

## 1. Benchmark Item Schema

Each benchmark item is stored as a JSON object with the following fields:

| Field | Type | Description |
|---|---|---|
| `item_id` | `string` | Unique identifier formatted as `<benchmark_version>-<template_id>-s<seed>-<language>-<variant_type>`. |
| `group_id` | `string` | Analytical grouping identifier. Base language variants share the base stem; paraphrase and distractor variants use their own variant-specific groups; changed-number variants use a new seed and group. |
| `parent_item_id` | `string \| null` | `null` for all base-language items. Every non-base item points to its corresponding original English base item. |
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

- **Base items:** English, Hindi, and Hinglish base prompts use `variant_type: "base"` and have `parent_item_id: null`. Their `group_id` is `<benchmark_version>-<template_id>-s<seed>`.
- **Paraphrase variants:** English paraphrases point to the original English base item's `item_id` through `parent_item_id`. They use a separate group ending in `-paraphrase`.
- **Distractor variants:** English, Hindi, and Hinglish distractor prompts point to the original English base item. They share a separate group ending in `-distractor`.
- **Changed-number variants:** These use a different seed and parameter set, and a separate group ending in `-changed_numbers`. Their `parent_item_id` still points to the original English base item.
- **Parent linking:** Every non-base item MUST reference an existing English base item with the same `benchmark_version` and `template_id`.
- **Answer preservation:** Paraphrase and distractor variants preserve the original parameters and expected answer. Changed-number variants use new parameters and an expected answer generated from those parameters.
- **Grouping purpose:** `group_id` defines the analytical comparison group; `parent_item_id` defines lineage. They are not interchangeable.

### Variant Conventions (Flip-Rate Grouping)

- **Base items** use `group_id = v1.0-<template>-s<seed>`.
- **Paraphrase and distractor items** use that stem plus `-paraphrase` or `-distractor` (`v1.0-<template>-s<seed>-paraphrase`, `v1.0-<template>-s<seed>-distractor`), so each variant type is its own group for flip-rate computation.
- **Changed-numbers items** use a new seed (`seed + 1000` or the next seed that produces different `params`) and their own group (`v1.0-<template>-s<seed2>-changed_numbers`), with `parent_item_id` still pointing to the original English base item.
- **`item_id`** follows `<stem>-<lang>-<variant>`.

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
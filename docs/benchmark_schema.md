# Benchmark Schema & Verifier Specification

## 1. Benchmark Item Schema

Each benchmark item is stored as a JSON object with the following fields:

| Field | Type | Description |
|---|---|---|
| `item_id` | `string` | Unique identifier formatted as `<benchmark_version>-<template_id>-s<seed>-<language>-<variant_type>` (e.g. `v1.0-discount_chain-s7-en-base`). |
| `group_id` | `string` | Group identifier shared by a base item and all of its variants, formatted as `<benchmark_version>-<template_id>-s<seed>` (e.g. `v1.0-discount_chain-s7`). |
| `parent_item_id` | `string \| null` | `null` for base English items; set to the base item's `item_id` for all language and adversarial variants. |
| `benchmark_version` | `string` | Benchmark release version (e.g. `v1.0`). |
| `template_id` | `string` | Identifier of the problem template (e.g. `discount_chain`). |
| `seed` | `integer` | Deterministic RNG seed used to generate `params`. |
| `params` | `object` | Key-value dictionary of concrete template parameters (e.g. `{"price": 1200, "d1": 10, "d2": 25}`). |
| `category` | `string` | Problem category (e.g. `maths`, `reasoning`). |
| `language` | `string` | Language code for the prompt (e.g. `en`, `hi`, `hinglish`). |
| `variant_type` | `string` | Variant classification (`base` for the canonical English item, or a variant identifier such as translation or adversarial perturbation). |
| `prompt` | `string` | Full prompt text sent to the model, including answer formatting instructions (e.g. `End your reply with a final line: Answer: <value>`). |
| `expected_answer` | `string` | Ground-truth answer stored as a string (supports integers, decimals, and exact fractions such as `"7/3"`). |
| `answer_type` | `string` | Expected representation type (e.g. `integer`, `rational`, `decimal`). |
| `tolerance` | `string` | Acceptable numeric tolerance as a string (e.g. `"0"` for exact match, `"0.01"` for approximate decimal answers). |
| `reviewed_by` | `string` | Reviewer who validated the item and expected answer. |

## 2. Language and Variant Linking Rules

- **Grouping**: A base item and all of its derived variants (translations, Hinglish rewrites, adversarial perturbations) share the exact same `group_id` (`<benchmark_version>-<template_id>-s<seed>`).
- **Base Item**: The canonical English item (`language: "en"`, `variant_type: "base"`) MUST have `parent_item_id: null`.
- **Variants**: Every non-base item MUST set `parent_item_id` to the `item_id` of its corresponding base English item (`<benchmark_version>-<template_id>-s<seed>-en-base`), and must preserve `benchmark_version`, `template_id`, `seed`, `params`, `expected_answer`, `answer_type`, and `tolerance` unless a variant explicitly defines otherwise.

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

- `response_text`: Raw text output from the model (or `None` when an execution error occurred).
- `item`: Benchmark item dictionary containing at least `expected_answer` and optional `tolerance` (defaults to `"0"`).
- `error`: Optional error description passed when a provider/execution error occurred.

### Output

Returns a dictionary with the following keys:

| Key | Type | Description |
|---|---|---|
| `verdict` | `string` | Outcome label: `PASS`, `FAIL`, `UNVERIFIABLE`, or `ERROR`. |
| `parsed_value` | `string \| null` | Raw numeric or fraction string extracted from the model response, or `None`. |
| `normalised_value` | `string \| null` | Normalised numeric/fraction string after cleaning (Devanagari numerals mapped to ASCII, commas in numbers removed, Unicode minus normalised, `*` stripped), or `None`. |
| `expected` | `string` | The item's `expected_answer`. |
| `comparison` | `string` | Comparison outcome: `exact`, `within_tolerance`, `mismatch`, or `no_answer`. |
| `extraction_method` | `string \| null` | Extraction strategy used: `answer_line` (first number on the final `Answer:` / `उत्तर:` / `uttar:` / `jawab:` / `javab:` line), `last_number` (fallback to the last number in the response), or `None`. |

## 4. Outcome Definitions

- **`PASS`**: The extracted value matches `expected_answer` exactly (`comparison: "exact"`), or `tolerance > 0` and $|got - want| \le tolerance$ (`comparison: "within_tolerance"`).
- **`FAIL`**: A numeric answer was extracted (`answer_line` or `last_number`), and it does not match `expected_answer` within `tolerance` (`comparison: "mismatch"`).
- **`UNVERIFIABLE`**: No numeric answer could be extracted from `response_text` (`comparison: "no_answer"`, `extraction_method: null`).
- **`ERROR`**: Returned by the verifier when `error` is non-empty; errors never count as `FAIL`.
- **`PROVIDER_ERROR`**: Set by the runner when an API or provider-level failure occurs (e.g. rate limits, network errors, timeouts), kept separate from verifier outcomes so infrastructure failures are never recorded as model `FAIL`s.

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

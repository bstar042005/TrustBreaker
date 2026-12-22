# TrustBreaker AI – Database Schema

## 1. Database

- Database: MongoDB
- Python MongoDB Driver: PyMongo
- Database name: trustbreaker

## 2. Collections

### 1. benchmark_items
Stores the original questions used to test AI models.

Fields:
- _id
- question
- category (maths / reasoning)
- expected_answer
- difficulty
- language
- benchmark_version
- created_at

### 2. adversarial_variants
Stores modified versions of benchmark questions.

Fields:
- _id
- parent_benchmark_id
- modified_prompt
- variation_type
- created_at

### 3. test_runs
Stores information about each testing session.

Fields:
- _id
- selected_models
- benchmark_ids
- total_questions
- run_status
- started_at
- completed_at

### 4. test_executions
Stores individual model responses.

Fields:
- _id
- run_id
- benchmark_id
- model_name
- prompt
- model_response
- provider
- execution_status
- timestamp

### 5. verifier_results
Stores independent verification results.

Fields:
- _id
- execution_id
- verifier_method
- expected_answer
- actual_answer
- outcome (PASS / FAIL / PARTIAL / UNVERIFIABLE)
- explanation
- verified_at

### 6. failure_records
Stores reproducible AI failures.

Fields:
- _id
- execution_id
- benchmark_id
- model_name
- prompt
- model_response
- expected_answer
- failure_reason
- verifier_method
- timestamp

### 7. verifier_eval_items
Stores labelled examples used to evaluate verifier reliability.

Fields:
- _id
- execution_id
- human_reviewed_label
- verifier_prediction
- review_notes

## 3. Relationships

- One test_run can contain multiple test_executions.
- One benchmark_item can have multiple adversarial_variants.
- One test_execution has a corresponding verifier_result.
- Failed executions can generate failure_records.
- verifier_eval_items are used to measure verifier performance.

## 4. Important Rules

- Preserve the original benchmark question and expected answer.
- Store modified prompts separately from original questions.
- Store exact model prompts and responses for reproducibility.
- Keep PROVIDER_ERROR separate from verifier outcomes.
- Do not treat an LLM judge as the sole source of ground truth.

from datetime import datetime, timezone

from app.services.gemini_adapter import GeminiAdapter
from app.services.groq_adapter import GroqAdapter
from app.services.failure_service import FailureService
from app.verifiers.math_sympy import verify
from app.utils.database import insert_document


class BenchmarkRunner:

    def __init__(self):
        self.adapters = {
            "gemini": None,
            "qwen": None
        }

        self.adapter_classes = {
            "gemini": GeminiAdapter,
            "qwen": GroqAdapter
        }

        self.failure_service = FailureService()

    def run_one(
        self,
        benchmark_item,
        model="gemini",
        replay_of_execution_id=None,
        run_id=None
    ):

        prompt = (
            benchmark_item.get("prompt")
            or benchmark_item.get("question")
        )

        if not prompt:
            raise ValueError("Benchmark prompt is missing")

        if model not in self.adapters:
            raise ValueError(f"Unsupported model: {model}")

        item_id = benchmark_item.get("item_id")

        execution = {
            "benchmark_id": item_id,
            "item_id": item_id,
            "group_id": benchmark_item.get("group_id"),
            "parent_item_id": benchmark_item.get("parent_item_id"),
            "benchmark_version": benchmark_item.get("benchmark_version"),
            "template_id": benchmark_item.get("template_id"),
            "seed": benchmark_item.get("seed"),
            "params": benchmark_item.get("params"),
            "variant_type": benchmark_item.get("variant_type"),

            "replay_of_execution_id": replay_of_execution_id,
            "is_replay": replay_of_execution_id is not None,
            "run_id": run_id,

            "prompt": prompt,
            "question": prompt,
            "expected_answer": benchmark_item.get("expected_answer"),
            "answer_type": benchmark_item.get("answer_type"),
            "tolerance": (
                benchmark_item.get("tolerance")
                if benchmark_item.get("tolerance") is not None
                else "0"
            ),
            "reviewed_by": benchmark_item.get("reviewed_by"),

            "model_key": model,
            "provider": "Google" if model == "gemini" else "Groq",
            "category": benchmark_item.get("category"),
            "difficulty": benchmark_item.get("difficulty"),
            "language": benchmark_item.get("language"),

            "created_at": datetime.now(timezone.utc),
            "execution_status": "completed",
            "outcome": None,
            "model": None,
            "model_response": None,
            "error": None
        }

        verifier_result = None

        # Step 1: Generate model response
        try:
            if self.adapters[model] is None:
                self.adapters[model] = self.adapter_classes[model]()

            result = self.adapters[model].generate_response(prompt)

            execution["model"] = result["model"]
            execution["model_response"] = result["response"]

        except Exception as e:
            execution["execution_status"] = "PROVIDER_ERROR"
            execution["outcome"] = None
            execution["error"] = str(e)

        # Step 2: Verify successful model responses
        if execution["execution_status"] == "completed":
            try:
                verifier_result = verify(
                    execution["model_response"],
                    benchmark_item
                )

                execution["outcome"] = verifier_result["verdict"]

            except Exception as e:
                execution["outcome"] = "UNVERIFIABLE"
                execution["verification_error"] = str(e)

        # Step 3: Save execution
        execution_id = insert_document(
            "test_executions",
            execution
        )

        execution.pop("_id", None)
        execution["execution_id"] = execution_id

        # Step 4: Save verifier result
        if verifier_result is not None:
            verifier_document = {
                "execution_id": execution_id,
                "verifier_method": "math_sympy",
                "expected_answer": benchmark_item.get("expected_answer"),
                "actual_answer": execution.get("model_response"),
                "outcome": verifier_result["verdict"],
                **verifier_result,
                "verified_at": datetime.now(timezone.utc)
            }

            insert_document(
                "verifier_results",
                verifier_document
            )

            # Step 5: Create failure record when verification fails
            self.failure_service.create_failure(
                execution,
                verifier_result
            )

        return execution

    def run_comparison(self, benchmark_item):

        results = {}

        for model in self.adapters:
            results[model] = self.run_one(
                benchmark_item,
                model=model
            )

        return results

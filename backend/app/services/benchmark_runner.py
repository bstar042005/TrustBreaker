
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
        replay_of_execution_id=None
    ):

        question = (
            benchmark_item.get("prompt")
            or benchmark_item.get("question")
        )

        if not question:
            raise ValueError("Benchmark question is missing")

        if model not in self.adapters:
            raise ValueError(f"Unsupported model: {model}")

        execution = {
            "benchmark_id": benchmark_item.get("item_id"),
            "benchmark_version": benchmark_item.get("benchmark_version"),

            # Replay tracking
            "replay_of_execution_id": replay_of_execution_id,
            "is_replay": replay_of_execution_id is not None,

            "question": question,
            "prompt": question,
            "expected_answer": benchmark_item.get("expected_answer"),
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

        # Step 1: Call the model
        try:
            if self.adapters[model] is None:
                self.adapters[model] = self.adapter_classes[model]()

            result = self.adapters[model].generate_response(question)

            execution["model"] = result["model"]
            execution["model_response"] = result["response"]

        except Exception as e:
            execution["execution_status"] = "PROVIDER_ERROR"
            execution["outcome"] = "ERROR"
            execution["error"] = str(e)

        # Step 2: Verify the model response separately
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

        # Step 3: Save execution as a new database record
        execution_id = insert_document(
            "test_executions",
            execution
        )

        execution["execution_id"] = execution_id

        # Step 4: Save verifier result
        if verifier_result:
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

            # Step 5: Save failure if verdict is FAIL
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

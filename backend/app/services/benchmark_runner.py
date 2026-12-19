
from datetime import datetime, timezone

from app.services.gemini_adapter import GeminiAdapter
from app.services.groq_adapter import GroqAdapter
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

    def run_one(self, benchmark_item, model="gemini"):
        question = benchmark_item.get("question")

        if not question:
            raise ValueError("Benchmark question is missing")

        if model not in self.adapters:
            raise ValueError(f"Unsupported model: {model}")

        execution = {
            "question": question,
            "expected_answer": benchmark_item.get("expected_answer"),
            "model_key": model,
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

        try:
            if self.adapters[model] is None:
                self.adapters[model] = self.adapter_classes[model]()

            result = self.adapters[model].generate_response(question)

            execution["model"] = result["model"]
            execution["model_response"] = result["response"]

        except Exception as e:
            execution["execution_status"] = "PROVIDER_ERROR"
            execution["error"] = str(e)

        execution_id = insert_document(
            "test_executions",
            execution
        )

        execution["execution_id"] = execution_id
        execution.pop("_id", None)

        return execution

    def run_comparison(self, benchmark_item):
        results = {}

        for model in self.adapters:
            results[model] = self.run_one(
                benchmark_item,
                model=model
            )

        return results

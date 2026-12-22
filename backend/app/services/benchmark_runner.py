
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

        prompt = benchmark_item.get("prompt") or benchmark_item.get("question")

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

            "prompt": prompt,
            "question": prompt,  # Backward compatibility

            "expected_answer": benchmark_item.get("expected_answer"),
            "answer_type": benchmark_item.get("answer_type"),
            "tolerance": benchmark_item.get("tolerance", "0"),
            "reviewed_by": benchmark_item.get("reviewed_by"),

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

            result = self.adapters[model].generate_response(prompt)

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

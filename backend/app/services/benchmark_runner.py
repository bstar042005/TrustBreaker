
from datetime import datetime, timezone

from app.services.gemini_adapter import GeminiAdapter
from app.utils.database import insert_document


class BenchmarkRunner:

    def __init__(self):
        self.gemini = GeminiAdapter()

    def run_one(self, benchmark_item):
        question = benchmark_item.get("question")

        if not question:
            raise ValueError("Benchmark question is missing")

        result = self.gemini.generate_response(question)

        execution = {
            "question": question,
            "expected_answer": benchmark_item.get("expected_answer"),
            "model": result["model"],
            "model_response": result["response"],
            "category": benchmark_item.get("category"),
            "difficulty": benchmark_item.get("difficulty"),
            "language": benchmark_item.get("language"),
            "created_at": datetime.now(timezone.utc)
        }

        execution_id = insert_document(
            "test_executions",
            execution
        )

        execution["execution_id"] = execution_id
        execution.pop("_id", None)

        return execution

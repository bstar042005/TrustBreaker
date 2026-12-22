
from app.services import benchmark_runner


def test_run_one_benchmark(monkeypatch):

    class FakeGeminiAdapter:
        def generate_response(self, question):
            return {
                "model": "test-model",
                "response": "5"
            }

    def fake_insert_document(collection_name, document):
        assert collection_name == "test_executions"
        assert document["question"] == "What is 2 + 3?"
        return "test-execution-id"

    monkeypatch.setattr(
        benchmark_runner,
        "GeminiAdapter",
        FakeGeminiAdapter
    )

    monkeypatch.setattr(
        benchmark_runner,
        "insert_document",
        fake_insert_document
    )

    runner = benchmark_runner.BenchmarkRunner()

    item = {
        "question": "What is 2 + 3?",
        "expected_answer": "5",
        "category": "maths",
        "difficulty": "easy",
        "language": "English"
    }

    result = runner.run_one(item)

    assert result["question"] == "What is 2 + 3?"
    assert result["expected_answer"] == "5"
    assert result["model_response"] == "5"
    assert result["model"] == "test-model"
    assert result["execution_id"] == "test-execution-id"
    assert "created_at" in result

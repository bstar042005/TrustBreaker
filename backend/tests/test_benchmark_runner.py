
from app.services import benchmark_runner


class FakeGeminiAdapter:
    def generate_response(self, question):
        return {
            "model": "gemini-test",
            "response": "5"
        }


class FakeGroqAdapter:
    def generate_response(self, question):
        return {
            "model": "qwen-test",
            "response": "5"
        }


def test_run_one_benchmark(monkeypatch):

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
        "GroqAdapter",
        FakeGroqAdapter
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

    assert result["model_response"] == "5"
    assert result["model_key"] == "gemini"
    assert result["execution_id"] == "test-execution-id"


def test_run_qwen(monkeypatch):

    monkeypatch.setattr(
        benchmark_runner,
        "GeminiAdapter",
        FakeGeminiAdapter
    )

    monkeypatch.setattr(
        benchmark_runner,
        "GroqAdapter",
        FakeGroqAdapter
    )

    monkeypatch.setattr(
        benchmark_runner,
        "insert_document",
        lambda collection_name, document: "qwen-test-id"
    )

    runner = benchmark_runner.BenchmarkRunner()

    item = {"question": "What is 2 + 3?"}

    result = runner.run_one(item, model="qwen")

    assert result["model_key"] == "qwen"
    assert result["model"] == "qwen-test"


def test_run_comparison(monkeypatch):

    saved_models = []

    def fake_insert_document(collection_name, document):
        saved_models.append(document["model_key"])
        return f"{document['model_key']}-id"

    monkeypatch.setattr(
        benchmark_runner,
        "GeminiAdapter",
        FakeGeminiAdapter
    )

    monkeypatch.setattr(
        benchmark_runner,
        "GroqAdapter",
        FakeGroqAdapter
    )

    monkeypatch.setattr(
        benchmark_runner,
        "insert_document",
        fake_insert_document
    )

    runner = benchmark_runner.BenchmarkRunner()

    item = {"question": "What is 2 + 3?"}

    results = runner.run_comparison(item)

    assert "gemini" in results
    assert "qwen" in results
    assert saved_models == ["gemini", "qwen"]

def test_provider_error_does_not_stop_comparison(monkeypatch):

    class FailingGemini:
        def generate_response(self, question):
            raise Exception("Gemini API unavailable")

    class WorkingQwen:
        def generate_response(self, question):
            return {
                "model": "qwen-test",
                "response": "100"
            }

    saved_records = []

    def fake_insert(collection_name, document):
        saved_records.append(document.copy())
        return f"test-{len(saved_records)}"

    monkeypatch.setattr(benchmark_runner, "GeminiAdapter", FailingGemini)
    monkeypatch.setattr(benchmark_runner, "GroqAdapter", WorkingQwen)
    monkeypatch.setattr(benchmark_runner, "insert_document", fake_insert)

    runner = benchmark_runner.BenchmarkRunner()

    item = {"question": "What is 25 multiplied by 4?"}

    results = runner.run_comparison(item)

    assert results["gemini"]["execution_status"] == "PROVIDER_ERROR"
    assert results["gemini"]["outcome"] is None

    assert results["qwen"]["execution_status"] == "completed"
    assert results["qwen"]["model_response"] == "100"

    assert len(saved_records) == 2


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


def setup_runner(monkeypatch, fake_insert):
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
        fake_insert
    )


def test_run_one_benchmark(monkeypatch):

    saved_collections = []

    def fake_insert(collection_name, document):
        saved_collections.append(collection_name)
        return f"test-{len(saved_collections)}"

    setup_runner(monkeypatch, fake_insert)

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
    assert result["execution_id"] == "test-1"
    assert result["outcome"] == "PASS"

    assert "test_executions" in saved_collections
    assert "verifier_results" in saved_collections


def test_run_qwen(monkeypatch):

    setup_runner(
        monkeypatch,
        lambda collection_name, document: "qwen-test-id"
    )

    runner = benchmark_runner.BenchmarkRunner()

    item = {"question": "What is 2 + 3?"}

    result = runner.run_one(item, model="qwen")

    assert result["model_key"] == "qwen"
    assert result["model"] == "qwen-test"
    assert result["outcome"] == "UNVERIFIABLE"


def test_run_comparison(monkeypatch):

    saved_models = []

    def fake_insert(collection_name, document):
        if collection_name == "test_executions":
            saved_models.append(document["model_key"])

        return f"{collection_name}-{len(saved_models)}"

    setup_runner(monkeypatch, fake_insert)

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
        saved_records.append((collection_name, document.copy()))
        return f"test-{len(saved_records)}"

    monkeypatch.setattr(
        benchmark_runner,
        "GeminiAdapter",
        FailingGemini
    )

    monkeypatch.setattr(
        benchmark_runner,
        "GroqAdapter",
        WorkingQwen
    )

    monkeypatch.setattr(
        benchmark_runner,
        "insert_document",
        fake_insert
    )

    runner = benchmark_runner.BenchmarkRunner()

    item = {"question": "What is 25 multiplied by 4?"}

    results = runner.run_comparison(item)

    assert results["gemini"]["execution_status"] == "PROVIDER_ERROR"
    assert results["gemini"]["outcome"] == "ERROR"

    assert results["qwen"]["execution_status"] == "completed"
    assert results["qwen"]["model_response"] == "100"

    execution_records = [
        record for collection, record in saved_records
        if collection == "test_executions"
    ]

    assert len(execution_records) == 2

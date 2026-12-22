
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

    saved_collections = []

    def fake_insert_document(collection_name, document):
        saved_collections.append(collection_name)

        if collection_name == "test_executions":
            assert document["question"] == "What is 2 + 3?"
            return "test-execution-id"

        if collection_name == "verifier_results":
            assert document["outcome"] == "PASS"
            return "verifier-test-id"

    monkeypatch.setattr(benchmark_runner, "GeminiAdapter", FakeGeminiAdapter)
    monkeypatch.setattr(benchmark_runner, "GroqAdapter", FakeGroqAdapter)
    monkeypatch.setattr(benchmark_runner, "insert_document", fake_insert_document)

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
    assert result["outcome"] == "PASS"
    assert saved_collections == ["test_executions", "verifier_results"]


def test_run_qwen(monkeypatch):

    monkeypatch.setattr(benchmark_runner, "GeminiAdapter", FakeGeminiAdapter)
    monkeypatch.setattr(benchmark_runner, "GroqAdapter", FakeGroqAdapter)

    monkeypatch.setattr(
        benchmark_runner,
        "insert_document",
        lambda collection_name, document: (
            "qwen-test-id" if collection_name == "test_executions"
            else "verifier-test-id"
        )
    )

    runner = benchmark_runner.BenchmarkRunner()

    item = {
        "question": "What is 2 + 3?",
        "expected_answer": "5"
    }

    result = runner.run_one(item, model="qwen")

    assert result["model_key"] == "qwen"
    assert result["model"] == "qwen-test"
    assert result["outcome"] == "PASS"


def test_run_comparison(monkeypatch):

    saved_models = []

    def fake_insert_document(collection_name, document):
        if collection_name == "test_executions":
            saved_models.append(document["model_key"])
            return f"{document['model_key']}-id"

        return "verifier-test-id"

    monkeypatch.setattr(benchmark_runner, "GeminiAdapter", FakeGeminiAdapter)
    monkeypatch.setattr(benchmark_runner, "GroqAdapter", FakeGroqAdapter)
    monkeypatch.setattr(benchmark_runner, "insert_document", fake_insert_document)

    runner = benchmark_runner.BenchmarkRunner()

    item = {
        "question": "What is 2 + 3?",
        "expected_answer": "5"
    }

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
        if collection_name == "test_executions":
            saved_records.append(document.copy())
            return f"test-{len(saved_records)}"

        return "verifier-test-id"

    monkeypatch.setattr(benchmark_runner, "GeminiAdapter", FailingGemini)
    monkeypatch.setattr(benchmark_runner, "GroqAdapter", WorkingQwen)
    monkeypatch.setattr(benchmark_runner, "insert_document", fake_insert)

    runner = benchmark_runner.BenchmarkRunner()

    item = {
        "question": "What is 25 multiplied by 4?",
        "expected_answer": "100"
    }

    results = runner.run_comparison(item)

    assert results["gemini"]["execution_status"] == "PROVIDER_ERROR"
    assert results["gemini"]["outcome"] == "ERROR"

    assert results["qwen"]["execution_status"] == "completed"
    assert results["qwen"]["model_response"] == "100"
    assert results["qwen"]["outcome"] == "PASS"

    assert len(saved_records) == 2


def test_run_megha_benchmark_schema(monkeypatch):

    saved_documents = {}

    class FakeAdapter:
        def generate_response(self, prompt):
            assert "shirt costs Rs 1200" in prompt
            return {
                "model": "gemini-test",
                "response": "810"
            }

    def fake_insert(collection_name, document):
        saved_documents[collection_name] = document.copy()

        if collection_name == "test_executions":
            return "schema-test-id"

        return "verifier-test-id"

    monkeypatch.setattr(benchmark_runner, "GeminiAdapter", FakeAdapter)
    monkeypatch.setattr(benchmark_runner, "insert_document", fake_insert)

    runner = benchmark_runner.BenchmarkRunner()

    item = {
        "item_id": "v1.0-discount_chain-s7-en-base",
        "group_id": "v1.0-discount_chain-s7",
        "parent_item_id": None,
        "benchmark_version": "v1.0",
        "template_id": "discount_chain",
        "seed": 7,
        "params": {"price": 1200, "d1": 10, "d2": 25},
        "category": "maths",
        "language": "en",
        "variant_type": "base",
        "prompt": "A shirt costs Rs 1200. What is the final price?",
        "expected_answer": "810",
        "answer_type": "integer",
        "tolerance": "0",
        "reviewed_by": "Megha"
    }

    result = runner.run_one(item)

    execution = saved_documents["test_executions"]
    verifier = saved_documents["verifier_results"]

    assert result["execution_id"] == "schema-test-id"
    assert execution["prompt"] == item["prompt"]
    assert execution["item_id"] == item["item_id"]
    assert execution["group_id"] == item["group_id"]
    assert execution["variant_type"] == "base"
    assert execution["tolerance"] == "0"
    assert execution["expected_answer"] == "810"
    assert execution["outcome"] == "PASS"

    assert verifier["outcome"] == "PASS"
    assert verifier["verifier_method"] == "math_sympy"
    assert result["model_response"] == "810"

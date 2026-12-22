
from app.services import failure_service


def test_create_failure(monkeypatch):

    saved_records = []

    def fake_insert(collection_name, document):
        saved_records.append((collection_name, document.copy()))
        return "failure-test-001"

    monkeypatch.setattr(
        failure_service,
        "insert_document",
        fake_insert
    )

    service = failure_service.FailureService()

    execution = {
        "execution_id": "execution-001",
        "benchmark_id": "B001",
        "model": "gemini-test",
        "provider": "Google",
        "benchmark_version": "1.0",
        "category": "maths",
        "prompt": "What is 2 + 3?",
        "model_response": "6",
        "expected_answer": "5",
        "execution_status": "completed"
    }

    verifier_result = {
        "verdict": "FAIL",
        "comparison": "mismatch"
    }

    result = service.create_failure(
        execution,
        verifier_result
    )

    assert result is not None
    assert result["failure_id"] == "failure-test-001"
    assert result["outcome"] == "FAIL"
    assert result["model_response"] == "6"
    assert result["expected_answer"] == "5"

    assert len(saved_records) == 1
    assert saved_records[0][0] == "failure_records"


def test_pass_does_not_create_failure(monkeypatch):

    def fake_insert(collection_name, document):
        raise AssertionError("Failure should not be inserted")

    monkeypatch.setattr(
        failure_service,
        "insert_document",
        fake_insert
    )

    service = failure_service.FailureService()

    result = service.create_failure(
        {"execution_status": "completed"},
        {"verdict": "PASS"}
    )

    assert result is None


def test_provider_error_does_not_create_failure(monkeypatch):

    def fake_insert(collection_name, document):
        raise AssertionError("Failure should not be inserted")

    monkeypatch.setattr(
        failure_service,
        "insert_document",
        fake_insert
    )

    service = failure_service.FailureService()

    result = service.create_failure(
        {"execution_status": "PROVIDER_ERROR"},
        {"verdict": "FAIL"}
    )

    assert result is None


from bson import ObjectId
from app import create_app
from app.routes import executions


def test_replay_execution(monkeypatch):

    original = {
        "_id": "original-id",
        "benchmark_id": "B001",
        "benchmark_version": "1.0",
        "prompt": "What is 2 + 3?",
        "expected_answer": "5",
        "category": "maths",
        "difficulty": "easy",
        "language": "English",
        "model_key": "gemini"
    }

    replay_result = {
        "execution_id": "new-replay-id",
        "model_key": "gemini",
        "model_response": "5",
        "replay_of_execution_id": "original-id",
        "is_replay": True
    }

    monkeypatch.setattr(
        executions.execution_service,
        "get_execution",
        lambda execution_id: original.copy()
    )

    def fake_run_one(
        benchmark_item,
        model="gemini",
        replay_of_execution_id=None
    ):
        assert replay_of_execution_id == "original-id"
        assert benchmark_item["prompt"] == original["prompt"]
        return replay_result

    monkeypatch.setattr(
        executions.benchmark_runner,
        "run_one",
        fake_run_one
    )

    app = create_app(init_db=False)
    client = app.test_client()

    response = client.post(
        "/api/executions/original-id/replay"
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["original_execution_id"] == "original-id"
    assert data["replay"]["execution_id"] == "new-replay-id"
    assert data["replay"]["replay_of_execution_id"] == "original-id"

    # Original execution remains unchanged
    assert original["prompt"] == "What is 2 + 3?"


def test_replay_execution_not_found(monkeypatch):

    monkeypatch.setattr(
        executions.execution_service,
        "get_execution",
        lambda execution_id: None
    )

    app = create_app(init_db=False)
    client = app.test_client()

    response = client.post(
        "/api/executions/unknown-id/replay"
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "Execution not found"


def test_replay_execution_strips_object_id_and_preserves_metadata(monkeypatch):
    original_id = ObjectId()
    original = {
        "_id": original_id,
        "benchmark_id": "v1.0-discount_chain-s7-en-base",
        "item_id": "v1.0-discount_chain-s7-en-base",
        "benchmark_version": "v1.0",
        "prompt": "A shirt costs Rs 2000.",
        "question": "A shirt costs Rs 2000.",
        "expected_answer": "1620",
        "answer_type": "integer",
        "tolerance": "0",
        "group_id": "v1.0-discount_chain-s7",
        "parent_item_id": None,
        "params": {"price": 2000, "d1": 10, "d2": 10},
        "template_id": "discount_chain",
        "seed": 7,
        "variant_type": "base",
        "reviewed_by": "pending",
        "category": "maths",
        "difficulty": "medium",
        "language": "en",
        "model_key": "qwen"
    }

    captured = {}

    monkeypatch.setattr(
        executions.execution_service,
        "get_execution",
        lambda execution_id: original.copy()
    )

    def fake_run_one(benchmark_item, model="gemini", replay_of_execution_id=None):
        captured["benchmark_item"] = benchmark_item
        captured["model"] = model
        captured["replay_of_execution_id"] = replay_of_execution_id
        return {
            "_id": ObjectId(),
            "execution_id": "new-replay-id",
            "model_key": model,
            "model_response": "Answer: 1620",
            "replay_of_execution_id": replay_of_execution_id,
            "is_replay": True
        }

    monkeypatch.setattr(
        executions.benchmark_runner,
        "run_one",
        fake_run_one
    )

    app = create_app(init_db=False)
    client = app.test_client()

    response = client.post(f"/api/executions/{original_id}/replay")
    assert response.status_code == 201

    data = response.get_json()
    assert data["original_execution_id"] == str(original_id)
    assert "_id" not in data["replay"]
    assert data["replay"]["execution_id"] == "new-replay-id"

    assert captured["model"] == "qwen"
    assert captured["replay_of_execution_id"] == str(original_id)
    for field in (
        "benchmark_id",
        "item_id",
        "benchmark_version",
        "prompt",
        "question",
        "expected_answer",
        "answer_type",
        "tolerance",
        "group_id",
        "parent_item_id",
        "params",
        "template_id",
        "seed",
        "variant_type",
        "reviewed_by",
        "category",
        "difficulty",
        "language",
    ):
        assert captured["benchmark_item"][field] == original[field]


def test_replay_execution_unsupported_model(monkeypatch):
    monkeypatch.setattr(
        executions.execution_service,
        "get_execution",
        lambda execution_id: {"_id": ObjectId(), "prompt": "2+2", "model_key": "unknown"}
    )

    app = create_app(init_db=False)
    client = app.test_client()

    response = client.post("/api/executions/some-id/replay")
    assert response.status_code == 400
    assert response.get_json()["error"] == "Original execution has an unsupported model"


def test_replay_execution_hides_internal_error(monkeypatch):
    monkeypatch.setattr(
        executions.execution_service,
        "get_execution",
        lambda execution_id: {"_id": ObjectId(), "prompt": "2+2", "model_key": "gemini"}
    )

    def failing_run_one(*args, **kwargs):
        raise RuntimeError("secret internal database credentials")

    monkeypatch.setattr(
        executions.benchmark_runner,
        "run_one",
        failing_run_one
    )

    app = create_app(init_db=False)
    client = app.test_client()

    response = client.post("/api/executions/some-id/replay")
    assert response.status_code == 500
    body = response.get_json()
    assert body["error"] == "Failed to replay execution"
    assert "secret internal database credentials" not in str(body)

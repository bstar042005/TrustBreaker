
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

    app = create_app()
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

    app = create_app()
    client = app.test_client()

    response = client.post(
        "/api/executions/unknown-id/replay"
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "Execution not found"

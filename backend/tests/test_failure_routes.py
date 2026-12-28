
from bson import ObjectId

from app import create_app
from app.routes import failures


def test_get_all_failures(monkeypatch):

    sample_failures = [
        {
            "_id": ObjectId(),
            "model_name": "gemini",
            "category": "maths",
            "outcome": "FAIL"
        }
    ]

    monkeypatch.setattr(
        failures.failure_service,
        "get_failures",
        lambda filters: sample_failures
    )

    app = create_app(init_db=False)
    client = app.test_client()

    response = client.get("/api/failures")

    assert response.status_code == 200
    assert response.json["count"] == 1
    assert response.json["failures"][0]["model_name"] == "gemini"


def test_filter_failures(monkeypatch):

    received_filters = {}

    def fake_get_failures(filters):
        received_filters.update(filters)
        return []

    monkeypatch.setattr(
        failures.failure_service,
        "get_failures",
        fake_get_failures
    )

    app = create_app(init_db=False)
    client = app.test_client()

    response = client.get(
        "/api/failures?model=gemini&category=maths&outcome=FAIL"
    )

    assert response.status_code == 200
    assert received_filters["model_key"] == "gemini"
    assert received_filters["category"] == "maths"
    assert received_filters["outcome"] == "FAIL"


def test_get_single_failure(monkeypatch):

    failure = {
        "_id": ObjectId(),
        "model_name": "qwen",
        "outcome": "FAIL"
    }

    monkeypatch.setattr(
        failures.failure_service,
        "get_failure",
        lambda failure_id: failure
    )

    app = create_app(init_db=False)
    client = app.test_client()

    response = client.get(
        f"/api/failures/{failure['_id']}"
    )

    assert response.status_code == 200
    assert response.json["model_name"] == "qwen"


def test_failure_not_found(monkeypatch):

    monkeypatch.setattr(
        failures.failure_service,
        "get_failure",
        lambda failure_id: None
    )

    app = create_app(init_db=False)
    client = app.test_client()

    response = client.get(
        f"/api/failures/{ObjectId()}"
    )

    assert response.status_code == 404
    assert response.json["error"] == "Failure record not found"

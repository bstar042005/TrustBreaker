from unittest.mock import patch
from app import create_app


def _client():
    app = create_app(init_db=False)
    app.config["TESTING"] = True
    return app.test_client()


def test_get_models():
    client = _client()
    res = client.get("/api/models")
    assert res.status_code == 200
    data = res.get_json()
    ids = [m["id"] for m in data["models"]]
    assert ids == ["gemini", "qwen"]


@patch("app.routes.api.find_documents")
def test_get_benchmarks(mock_find):
    mock_find.return_value = [
        {"item_id": "v1.0-discount-s1-en-base", "language": "en", "variant_type": "base"}
    ]
    client = _client()
    res = client.get("/api/benchmarks?language=en")
    assert res.status_code == 200
    data = res.get_json()
    assert data["total"] == 1
    assert data["items"][0]["item_id"] == "v1.0-discount-s1-en-base"


@patch("app.routes.api.update_document")
@patch("app.routes.api.benchmark_runner.run_one")
@patch("app.routes.api.find_document")
@patch("app.routes.api.insert_document")
def test_start_run_and_validation(mock_insert, mock_find_doc, mock_run_one, mock_update):
    client = _client()
    bad = client.post("/api/runs", json={"models": ["llama"], "item_ids": ["i1"]})
    assert bad.status_code == 400

    mock_find_doc.return_value = {"item_id": "i1", "prompt": "2+2?", "expected_answer": "4"}
    mock_run_one.return_value = {"execution_id": "e1", "outcome": "PASS"}
    res = client.post("/api/runs", json={"models": ["gemini", "qwen"], "item_ids": ["i1"]})
    assert res.status_code == 201
    data = res.get_json()
    assert data["status"] == "completed"
    assert data["completed_executions"] == 2
    assert mock_insert.called
    assert mock_update.called
    update_fields = mock_update.call_args[0][2]["$set"]
    assert update_fields["run_status"] == "completed"
    assert update_fields["completed_executions"] == 2
    assert update_fields["completed_at"] is not None


@patch("app.routes.api.find_document")
@patch("app.routes.api.insert_document")
def test_start_run_missing_item_ids_returns_404(mock_insert, mock_find_doc):
    mock_find_doc.return_value = None
    client = _client()
    res = client.post("/api/runs", json={"models": ["gemini"], "item_ids": ["missing_1"]})
    assert res.status_code == 404
    data = res.get_json()
    assert "missing_1" in data["missing_item_ids"]
    assert not mock_insert.called


@patch("app.routes.api.update_document")
@patch("app.routes.api.benchmark_runner.run_one")
@patch("app.routes.api.find_document")
@patch("app.routes.api.insert_document")
def test_start_run_runner_exception_marks_failed(mock_insert, mock_find_doc, mock_run_one, mock_update):
    mock_find_doc.return_value = {"item_id": "i1", "prompt": "2+2?", "expected_answer": "4"}
    mock_run_one.side_effect = [
        {"execution_id": "e1", "outcome": "PASS"},
        RuntimeError("Unexpected runner crash"),
    ]
    client = _client()
    res = client.post("/api/runs", json={"models": ["gemini", "qwen"], "item_ids": ["i1"]})
    assert res.status_code == 500
    data = res.get_json()
    assert data["status"] == "failed"
    assert data["completed_executions"] == 1
    assert "Unexpected runner crash" not in data["error"]
    update_fields = mock_update.call_args[0][2]["$set"]
    assert update_fields["run_status"] == "failed"
    assert update_fields["completed_executions"] == 1
    assert update_fields["error"] == "Internal server error"
    assert "Unexpected runner crash" not in update_fields["error"]


@patch("app.routes.api.update_document")
@patch("app.routes.api.benchmark_runner.run_one")
@patch("app.routes.api.find_document")
@patch("app.routes.api.insert_document")
def test_start_run_counts_provider_error_as_completed(mock_insert, mock_find_doc, mock_run_one, mock_update):
    mock_find_doc.return_value = {"item_id": "i1", "prompt": "2+2?", "expected_answer": "4"}
    mock_run_one.return_value = {
        "execution_id": "e1",
        "execution_status": "PROVIDER_ERROR",
        "outcome": None,
    }
    client = _client()
    res = client.post("/api/runs", json={"models": ["gemini"], "item_ids": ["i1"]})
    assert res.status_code == 201
    data = res.get_json()
    assert data["status"] == "completed"
    assert data["completed_executions"] == 1
    update_fields = mock_update.call_args[0][2]["$set"]
    assert update_fields["run_status"] == "completed"
    assert update_fields["completed_executions"] == 1


@patch("app.routes.api.find_documents")
def test_get_analytics_summary(mock_find):
    mock_find.return_value = [
        {"model_key": "gemini", "language": "en", "variant_type": "base", "execution_status": "completed", "outcome": "PASS"},
        {"model_key": "gemini", "language": "en", "variant_type": "base", "execution_status": "PROVIDER_ERROR", "outcome": None},
    ]
    client = _client()
    res = client.get("/api/analytics/summary")
    assert res.status_code == 200
    groups = res.get_json()["groups"]
    assert len(groups) == 1
    assert groups[0]["pass"] == 1
    assert groups[0]["provider_error"] == 1
    assert groups[0]["verified_total"] == 1


@patch("app.routes.api.find_documents")
def test_export_csv_and_json(mock_find):
    mock_find.return_value = [{"item_id": "i1", "outcome": "PASS"}]
    client = _client()
    csv_res = client.post("/api/exports", json={"format": "csv", "scope": "results"})
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.content_type

    json_res = client.post("/api/exports", json={"format": "json", "scope": "results"})
    assert json_res.status_code == 200
    assert json_res.get_json()["records"][0]["item_id"] == "i1"


@patch("app.routes.api.find_documents")
def test_export_failures_filters_by_run_id(mock_find):
    mock_find.return_value = [{"item_id": "i1", "run_id": "run_123", "outcome": "FAIL"}]
    client = _client()
    res = client.post("/api/exports", json={"format": "json", "scope": "failures", "run_id": "run_123"})
    assert res.status_code == 200
    mock_find.assert_called_with("failure_records", {"run_id": "run_123"})


@patch("app.routes.api.find_documents")
def test_analytics_summary_filters_language_and_variant_type(mock_find):
    mock_find.return_value = []
    client = _client()
    res = client.get("/api/analytics/summary?run_id=r1&model=qwen&language=hi&variant_type=distractor")
    assert res.status_code == 200
    mock_find.assert_called_with(
        "test_executions",
        {"run_id": "r1", "model_key": "qwen", "language": "hi", "variant_type": "distractor"},
    )


@patch("app.routes.api.update_document")
@patch("app.routes.api.benchmark_runner.run_one")
@patch("app.routes.api.find_documents")
@patch("app.routes.api.find_document")
@patch("app.routes.api.insert_document")
def test_replay_run_uses_requested_models_and_validates(
    mock_insert, mock_find_doc, mock_find_docs, mock_run_one, mock_update
):
    mock_find_doc.return_value = {"run_id": "run_1", "selected_models": ["gemini"], "item_ids": ["i1"]}
    mock_find_docs.return_value = [
        {"_id": "exec_1", "execution_id": "exec_1", "item_id": "i1", "prompt": "2+2?", "model_key": "gemini"}
    ]
    client = _client()

    bad = client.post("/api/runs/run_1/replay", json={"models": ["llama"]})
    assert bad.status_code == 400

    res = client.post("/api/runs/run_1/replay", json={"models": ["gemini", "qwen"]})
    assert res.status_code == 201
    data = res.get_json()
    assert data["replay_of"] == "run_1"
    assert data["completed_executions"] == 2
    assert mock_run_one.call_count == 2
    called_models = [call.kwargs["model"] for call in mock_run_one.call_args_list]
    assert called_models == ["gemini", "qwen"]
    assert all(call.kwargs["replay_of_execution_id"] == "exec_1" for call in mock_run_one.call_args_list)
    assert mock_update.called


@patch("app.routes.api.find_documents")
def test_get_benchmarks_invalid_pagination_returns_400(mock_find):
    mock_find.return_value = []
    client = _client()
    assert client.get("/api/benchmarks?page=abc").status_code == 400
    assert client.get("/api/benchmarks?page_size=xyz").status_code == 400


@patch("app.routes.api.find_document")
def test_replay_run_invalid_execution_ids_returns_400(mock_find_doc):
    mock_find_doc.return_value = {"run_id": "run_1", "selected_models": ["gemini"], "item_ids": ["i1"]}
    client = _client()
    assert client.post("/api/runs/run_1/replay", json={"execution_ids": "exec_1"}).status_code == 400
    assert client.post("/api/runs/run_1/replay", json={"execution_ids": [123]}).status_code == 400


def test_get_verifier_evaluation():
    client = _client()
    res = client.get("/api/verifier/evaluation")
    assert res.status_code == 200
    data = res.get_json()
    for key in ("labelled_items", "confusion_matrix", "verifier_path", "metrics_status"):
        assert key in data


def test_start_run_invalid_types_returns_400():
    client = _client()
    res_models = client.post("/api/runs", json={"models": "gemini", "item_ids": ["i1"]})
    assert res_models.status_code == 400
    assert "'models' must be a list" in res_models.get_json()["error"]

    res_items = client.post("/api/runs", json={"models": ["gemini"], "item_ids": "i1"})
    assert res_items.status_code == 400
    assert "'item_ids' must be a list" in res_items.get_json()["error"]


@patch("app.routes.api.update_document")
@patch("app.routes.api.benchmark_runner.run_one")
@patch("app.routes.api.find_documents")
@patch("app.routes.api.find_document")
@patch("app.routes.api.insert_document")
def test_replay_run_runner_exception_hides_internal_error(
    mock_insert, mock_find_doc, mock_find_docs, mock_run_one, mock_update
):
    mock_find_doc.return_value = {"run_id": "run_1", "selected_models": ["gemini"], "item_ids": ["i1"]}
    mock_find_docs.return_value = [{"_id": "e1", "execution_id": "e1", "model_key": "gemini", "item_id": "i1"}]
    mock_run_one.side_effect = RuntimeError("Sensitive DB connection string")

    client = _client()
    res = client.post("/api/runs/run_1/replay", json={})
    assert res.status_code == 500
    data = res.get_json()
    assert data["status"] == "failed"
    assert "Sensitive DB connection string" not in data["error"]
    update_fields = mock_update.call_args[0][2]["$set"]
    assert update_fields["error"] == "Internal server error"
    assert "Sensitive DB connection string" not in update_fields["error"]


@patch("app.routes.api.find_documents")
def test_export_csv_with_varying_record_fields(mock_find):
    mock_find.return_value = [
        {"execution_id": "e1", "outcome": "PASS"},
        {"execution_id": "e2", "outcome": "FAIL", "failure_reason": "wrong_answer"},
    ]
    client = _client()
    res = client.post("/api/exports", json={"format": "csv", "scope": "results"})
    assert res.status_code == 200
    lines = res.data.decode("utf-8").strip().splitlines()
    assert lines[0] == "execution_id,outcome,failure_reason"
    assert lines[1] == "e1,PASS,"
    assert lines[2] == "e2,FAIL,wrong_answer"


@patch("app.routes.api.find_documents")
@patch("app.routes.api.find_document")
def test_replay_run_no_matching_execution_ids_returns_404(mock_find_doc, mock_find_docs):
    mock_find_doc.return_value = {"run_id": "run_1", "selected_models": ["gemini"], "item_ids": ["i1"]}
    mock_find_docs.return_value = [{"_id": "e1", "execution_id": "e1", "model_key": "gemini"}]
    client = _client()
    res = client.post("/api/runs/run_1/replay", json={"execution_ids": ["nonexistent_id"]})
    assert res.status_code == 404
    assert "No matching executions" in res.get_json()["error"]

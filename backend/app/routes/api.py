import csv
import io
import json
import logging
import os
import uuid
from datetime import datetime, timezone

from flask import Blueprint, Response, jsonify, request

from app.services.benchmark_runner import BenchmarkRunner
from app.utils.database import (
    find_document,
    find_documents,
    insert_document,
    update_document,
)

api_bp = Blueprint("api", __name__)
benchmark_runner = BenchmarkRunner()
logger = logging.getLogger(__name__)

SUPPORTED_MODELS = [
    {"id": "gemini", "name": "Google Gemini", "provider": "Google"},
    {"id": "qwen", "name": "Qwen (Groq)", "provider": "Groq"},
]
SUPPORTED_MODEL_IDS = {m["id"] for m in SUPPORTED_MODELS}


def _serialize(doc):
    if doc is None:
        return None
    out = dict(doc)
    if "_id" in out:
        out["_id"] = str(out["_id"])
    for key, val in list(out.items()):
        if hasattr(val, "isoformat"):
            out[key] = val.isoformat()
    return out


def _repo_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


@api_bp.route("/api/models", methods=["GET"])
def get_models():
    return jsonify({"models": SUPPORTED_MODELS}), 200


@api_bp.route("/api/benchmarks", methods=["GET"])
def get_benchmarks():
    query = {}
    for field in ("language", "difficulty", "category", "variant_type"):
        val = request.args.get(field)
        if val:
            query[field] = val

    items = [_serialize(doc) for doc in find_documents("benchmark_items", query)]
    try:
        page = max(int(request.args.get("page", 1)), 1)
        page_size = max(min(int(request.args.get("page_size", 50)), 200), 1)
    except ValueError:
        return jsonify({"error": "'page' and 'page_size' must be valid integers"}), 400
    start = (page - 1) * page_size
    paged = items[start : start + page_size]

    return jsonify({
        "items": paged,
        "page": page,
        "page_size": page_size,
        "total": len(items),
    }), 200


@api_bp.route("/api/runs", methods=["GET"])
def list_runs():
    runs = [_serialize(r) for r in find_documents("test_runs", {})]
    runs.sort(key=lambda r: r.get("started_at") or "", reverse=True)
    return jsonify({"runs": runs}), 200


@api_bp.route("/api/runs", methods=["POST"])
def start_run():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400
    models = body.get("models")
    item_ids = body.get("item_ids")

    if models is None or item_ids is None:
        return jsonify({"error": "Both 'models' and 'item_ids' are required"}), 400
    if not isinstance(models, list):
        return jsonify({"error": "'models' must be a list"}), 400
    if not isinstance(item_ids, list):
        return jsonify({"error": "'item_ids' must be a list"}), 400
    if not models or not item_ids:
        return jsonify({"error": "Both 'models' and 'item_ids' are required"}), 400

    invalid_models = [m for m in models if m not in SUPPORTED_MODEL_IDS]
    if invalid_models:
        return jsonify({"error": f"Unsupported models: {', '.join(invalid_models)}"}), 400

    items = []
    missing_ids = []
    for item_id in item_ids:
        item = find_document("benchmark_items", {"item_id": item_id})
        if not item:
            missing_ids.append(item_id)
        else:
            items.append(item)

    if missing_ids:
        return jsonify({
            "error": f"Benchmark items not found: {', '.join(missing_ids)}",
            "missing_item_ids": missing_ids,
        }), 404

    run_id = f"run_{uuid.uuid4().hex[:10]}"
    now = datetime.now(timezone.utc)
    total_executions = len(models) * len(items)

    run_doc = {
        "run_id": run_id,
        "selected_models": models,
        "item_ids": item_ids,
        "total_questions": len(items),
        "total_executions": total_executions,
        "completed_executions": 0,
        "run_status": "running",
        "started_at": now,
        "completed_at": None,
        "replay_of": None,
    }
    insert_document("test_runs", run_doc)

    completed = 0
    try:
        for item in items:
            for model in models:
                benchmark_runner.run_one(item, model=model, run_id=run_id)
                completed += 1
    except Exception:
        logger.exception("Run '%s' failed", run_id)
        update_document(
            "test_runs",
            {"run_id": run_id},
            {
                "$set": {
                    "completed_executions": completed,
                    "run_status": "failed",
                    "completed_at": datetime.now(timezone.utc),
                    "error": "Internal server error",
                }
            },
        )
        return jsonify({
            "error": f"Run '{run_id}' failed due to an internal error",
            "run_id": run_id,
            "status": "failed",
            "completed_executions": completed,
        }), 500

    update_document(
        "test_runs",
        {"run_id": run_id},
        {
            "$set": {
                "completed_executions": completed,
                "run_status": "completed",
                "completed_at": datetime.now(timezone.utc),
            }
        },
    )

    return jsonify({
        "run_id": run_id,
        "status": "completed",
        "completed_executions": completed,
    }), 201


@api_bp.route("/api/runs/<run_id>", methods=["GET"])
def get_run(run_id):
    run = find_document("test_runs", {"run_id": run_id})
    if not run:
        return jsonify({"error": f"Run '{run_id}' not found"}), 404
    return jsonify(_serialize(run)), 200


@api_bp.route("/api/runs/<run_id>/results", methods=["GET"])
def get_run_results(run_id):
    query = {"run_id": run_id}
    if request.args.get("model"):
        query["model_key"] = request.args.get("model")
    for field in ("language", "outcome", "variant_type"):
        val = request.args.get(field)
        if val:
            query[field] = val

    results = [_serialize(r) for r in find_documents("test_executions", query)]
    for r in results:
        if "model_name" not in r and "model_key" in r:
            r["model_name"] = r["model_key"]
    return jsonify({"results": results, "total": len(results)}), 200


@api_bp.route("/api/runs/<run_id>/replay", methods=["POST"])
def replay_run(run_id):
    source_run = find_document("test_runs", {"run_id": run_id})
    if not source_run:
        return jsonify({"error": f"Run '{run_id}' not found"}), 404

    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400
    execution_ids = body.get("execution_ids")
    if execution_ids is None:
        execution_ids = []
    elif not isinstance(execution_ids, list) or not all(isinstance(eid, str) for eid in execution_ids):
        return jsonify({"error": "'execution_ids' must be a list of strings"}), 400
    requested_models = body.get("models")

    if requested_models is not None:
        if not isinstance(requested_models, list) or not requested_models:
            return jsonify({"error": "'models' must be a non-empty list"}), 400
        invalid_models = [m for m in requested_models if m not in SUPPORTED_MODEL_IDS]
        if invalid_models:
            return jsonify({"error": f"Unsupported models: {', '.join(invalid_models)}"}), 400

    source_results = find_documents("test_executions", {"run_id": run_id})
    if execution_ids:
        target_results = [
            r for r in source_results
            if str(r.get("_id")) in execution_ids or r.get("execution_id") in execution_ids
        ]
        if not target_results:
            return jsonify({"error": "No matching executions found for the requested 'execution_ids'"}), 404
    else:
        target_results = source_results

    replay_pairs = []
    for orig in target_results:
        models_for_item = requested_models if requested_models else [orig.get("model_key")]
        for model_key in models_for_item:
            if model_key in SUPPORTED_MODEL_IDS:
                replay_pairs.append((orig, model_key))

    models_summary = requested_models or source_run.get("selected_models") or ["gemini"]
    new_run_id = f"run_{uuid.uuid4().hex[:10]}"
    insert_document("test_runs", {
        "run_id": new_run_id,
        "selected_models": models_summary,
        "item_ids": source_run.get("item_ids", []),
        "total_questions": len(target_results),
        "total_executions": len(replay_pairs),
        "completed_executions": 0,
        "run_status": "running",
        "started_at": datetime.now(timezone.utc),
        "completed_at": None,
        "replay_of": run_id,
    })

    completed = 0
    try:
        for orig, model_key in replay_pairs:
            benchmark_runner.run_one(
                orig,
                model=model_key,
                replay_of_execution_id=str(orig.get("_id") or orig.get("execution_id")),
                run_id=new_run_id,
            )
            completed += 1
    except Exception:
        logger.exception("Replay '%s' failed", new_run_id)
        update_document(
            "test_runs",
            {"run_id": new_run_id},
            {
                "$set": {
                    "completed_executions": completed,
                    "run_status": "failed",
                    "completed_at": datetime.now(timezone.utc),
                    "error": "Internal server error",
                }
            },
        )
        return jsonify({
            "error": f"Replay '{new_run_id}' failed due to an internal error",
            "run_id": new_run_id,
            "status": "failed",
            "completed_executions": completed,
        }), 500

    update_document(
        "test_runs",
        {"run_id": new_run_id},
        {
            "$set": {
                "completed_executions": completed,
                "run_status": "completed",
                "completed_at": datetime.now(timezone.utc),
            }
        },
    )

    return jsonify({
        "run_id": new_run_id,
        "status": "completed",
        "replay_of": run_id,
        "completed_executions": completed,
    }), 201


@api_bp.route("/api/analytics/summary", methods=["GET"])
def get_analytics_summary():
    query = {}
    if request.args.get("run_id"):
        query["run_id"] = request.args.get("run_id")
    if request.args.get("model"):
        query["model_key"] = request.args.get("model")
    if request.args.get("language"):
        query["language"] = request.args.get("language")
    if request.args.get("variant_type"):
        query["variant_type"] = request.args.get("variant_type")

    executions = find_documents("test_executions", query)
    buckets = {}
    for ex in executions:
        model_name = ex.get("model_key") or ex.get("model_name") or "unknown"
        language = ex.get("language") or "en"
        variant_type = ex.get("variant_type") or "base"
        key = (model_name, language, variant_type)
        if key not in buckets:
            buckets[key] = {
                "model_name": model_name,
                "language": language,
                "variant_type": variant_type,
                "pass": 0,
                "fail": 0,
                "partial": 0,
                "unverifiable": 0,
                "provider_error": 0,
                "verified_total": 0,
            }
        b = buckets[key]
        if ex.get("execution_status") == "PROVIDER_ERROR":
            b["provider_error"] += 1
        else:
            outcome = (ex.get("outcome") or "").upper()
            if outcome == "PASS":
                b["pass"] += 1
                b["verified_total"] += 1
            elif outcome == "FAIL":
                b["fail"] += 1
                b["verified_total"] += 1
            elif outcome == "PARTIAL":
                b["partial"] += 1
                b["verified_total"] += 1
            else:
                b["unverifiable"] += 1

    return jsonify({"groups": list(buckets.values())}), 200


@api_bp.route("/api/exports", methods=["POST"])
def export_results():
    body = request.get_json(silent=True) or {}
    fmt = "json" if body.get("format") == "json" else "csv"
    scope = "failures" if body.get("scope") == "failures" else "results"
    run_id = body.get("run_id")

    if scope == "failures":
        query = {"run_id": run_id} if run_id else {}
        records = [_serialize(r) for r in find_documents("failure_records", query)]
    else:
        query = {"run_id": run_id} if run_id else {}
        records = [_serialize(r) for r in find_documents("test_executions", query)]

    if fmt == "json":
        payload = json.dumps({"scope": scope, "run_id": run_id, "records": records}, indent=2)
        return Response(
            payload,
            status=200,
            mimetype="application/json",
            headers={"Content-Disposition": f"attachment; filename=trustbreaker_{scope}.json"},
        )

    output = io.StringIO()
    if records:
        headers = list(dict.fromkeys(key for record in records for key in record.keys()))
        writer = csv.DictWriter(output, fieldnames=headers, restval="")
        writer.writeheader()
        writer.writerows(records)

    return Response(
        output.getvalue(),
        status=200,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename=trustbreaker_{scope}.csv"},
    )


@api_bp.route("/api/verifier/evaluation", methods=["GET"])
def get_verifier_evaluation():
    eval_path = os.path.join(_repo_root(), "data", "verifier_eval_results.json")
    if not os.path.exists(eval_path):
        return jsonify({"error": "Verifier evaluation results not found"}), 404
    with open(eval_path, encoding="utf-8") as f:
        data = json.load(f)
    return jsonify(data), 200

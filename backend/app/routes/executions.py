import logging
from flask import Blueprint, jsonify

from app.services.execution_service import ExecutionService
from app.services.benchmark_runner import BenchmarkRunner


logger = logging.getLogger(__name__)
executions_bp = Blueprint("executions", __name__)

execution_service = ExecutionService()
benchmark_runner = BenchmarkRunner()


@executions_bp.route(
    "/api/executions/<execution_id>/replay",
    methods=["POST"]
)
def replay_execution(execution_id):

    original = execution_service.get_execution(execution_id)

    if original is None:
        return jsonify({
            "error": "Execution not found"
        }), 404

    prompt = original.get("prompt") or original.get("question")
    item_id = original.get("item_id") or original.get("benchmark_id")
    tolerance = original.get("tolerance")

    benchmark_item = {
        "benchmark_id": original.get("benchmark_id") or item_id,
        "item_id": item_id,
        "benchmark_version": original.get("benchmark_version"),
        "prompt": prompt,
        "question": original.get("question") or prompt,
        "expected_answer": original.get("expected_answer"),
        "answer_type": original.get("answer_type"),
        "tolerance": tolerance if tolerance is not None else "0",
        "group_id": original.get("group_id"),
        "parent_item_id": original.get("parent_item_id"),
        "params": original.get("params"),
        "template_id": original.get("template_id"),
        "seed": original.get("seed"),
        "variant_type": original.get("variant_type"),
        "reviewed_by": original.get("reviewed_by"),
        "category": original.get("category"),
        "difficulty": original.get("difficulty"),
        "language": original.get("language")
    }

    model = original.get("model_key")

    if model not in ("gemini", "qwen"):
        return jsonify({
            "error": "Original execution has an unsupported model"
        }), 400

    try:
        replay_result = benchmark_runner.run_one(
            benchmark_item,
            model=model,
            replay_of_execution_id=execution_id
        )

        replay_payload = (
            dict(replay_result)
            if isinstance(replay_result, dict)
            else replay_result
        )
        if isinstance(replay_payload, dict):
            replay_payload.pop("_id", None)

        return jsonify({
            "message": "Execution replayed successfully",
            "original_execution_id": execution_id,
            "replay": replay_payload
        }), 201

    except Exception:
        logger.exception(
            "Failed to replay execution %s",
            execution_id
        )
        return jsonify({
            "error": "Failed to replay execution"
        }), 500

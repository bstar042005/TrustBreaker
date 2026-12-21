
from flask import Blueprint, jsonify

from app.services.execution_service import ExecutionService
from app.services.benchmark_runner import BenchmarkRunner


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

    benchmark_item = {
        "item_id": original.get("benchmark_id"),
        "benchmark_version": original.get("benchmark_version"),
        "prompt": original.get("prompt") or original.get("question"),
        "expected_answer": original.get("expected_answer"),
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

        return jsonify({
            "message": "Execution replayed successfully",
            "original_execution_id": execution_id,
            "replay": replay_result
        }), 201

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

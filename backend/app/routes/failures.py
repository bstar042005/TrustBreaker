
from flask import Blueprint, jsonify, request

from app.services.failure_service import FailureService


failures_bp = Blueprint("failures", __name__)

failure_service = FailureService()


def serialize_failure(failure):

    if not failure:
        return None

    serialized = dict(failure)

    if "_id" in serialized:
        serialized["_id"] = str(serialized["_id"])

    timestamp = serialized.get("timestamp")
    if hasattr(timestamp, "isoformat"):
        serialized["timestamp"] = timestamp.isoformat()

    return serialized


@failures_bp.route("/api/failures", methods=["GET"])
def get_failures():

    filters = {
        "model_key": request.args.get("model"),
        "category": request.args.get("category"),
        "outcome": request.args.get("outcome")
    }

    failures = failure_service.get_failures(filters)

    results = [
        serialize_failure(failure)
        for failure in failures
    ]

    return jsonify({
        "count": len(results),
        "failures": results
    }), 200


@failures_bp.route("/api/failures/<failure_id>", methods=["GET"])
def get_failure(failure_id):

    failure = failure_service.get_failure(failure_id)

    if failure is None:
        return jsonify({
            "error": "Failure record not found"
        }), 404

    return jsonify(serialize_failure(failure)), 200

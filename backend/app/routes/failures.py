
from flask import Blueprint, jsonify, request
from bson import ObjectId

from app.services.failure_service import FailureService


failures_bp = Blueprint("failures", __name__)

failure_service = FailureService()


def serialize_failure(failure):

    if not failure:
        return None

    failure["_id"] = str(failure["_id"])

    if isinstance(failure.get("timestamp"), object):
        if hasattr(failure.get("timestamp"), "isoformat"):
            failure["timestamp"] = failure["timestamp"].isoformat()

    return failure


@failures_bp.route("/api/failures", methods=["GET"])
def get_failures():

    filters = {
        "model_name": request.args.get("model"),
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


from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId

from app.utils.database import (
    insert_document,
    find_documents,
    find_document
)


class FailureService:

    def create_failure(self, execution, verifier_result=None):

        if execution.get("execution_status") == "PROVIDER_ERROR":
            return None

        if not verifier_result:
            return None

        outcome = verifier_result.get("verdict")

        if outcome != "FAIL":
            return None

        failure = {
            "execution_id": execution.get("execution_id"),
            "benchmark_id": execution.get("benchmark_id"),
            "model_key": execution.get("model_key"),
            "model_name": execution.get("model"),
            "provider": execution.get("provider"),
            "benchmark_version": execution.get("benchmark_version"),
            "category": execution.get("category"),
            "prompt": execution.get("prompt") or execution.get("question"),
            "model_response": execution.get("model_response"),
            "expected_answer": execution.get("expected_answer"),
            "outcome": outcome,
            "failure_reason": verifier_result.get("comparison"),
            "verifier_method": "math_sympy",
            "verifier_result": verifier_result,
            "timestamp": datetime.now(timezone.utc)
        }

        failure_id = insert_document(
            "failure_records",
            failure
        )

        failure.pop("_id", None)
        failure["failure_id"] = failure_id

        return failure

    def get_failures(self, filters=None):

        filters = filters or {}
        query = {}

        for field in ("model_key", "model_name", "category", "outcome"):
            if filters.get(field):
                query[field] = filters[field]

        return find_documents("failure_records", query)

    def get_failure(self, failure_id):

        try:
            object_id = ObjectId(failure_id)
        except (InvalidId, TypeError):
            return None

        return find_document(
            "failure_records",
            {"_id": object_id}
        )

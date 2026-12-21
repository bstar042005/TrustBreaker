
from bson import ObjectId
from bson.errors import InvalidId

from app.utils.database import find_document


class ExecutionService:

    def get_execution(self, execution_id):

        try:
            object_id = ObjectId(execution_id)
        except (InvalidId, TypeError):
            return None

        return find_document(
            "test_executions",
            {"_id": object_id}
        )

import logging
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from config import Config

logger = logging.getLogger(__name__)

client = None
db = None

COLLECTIONS = [
    "benchmark_items",
    "adversarial_variants",
    "test_runs",
    "test_executions",
    "verifier_results",
    "failure_records",
    "verifier_eval_items"
]


def connect_db():
    global client, db

    if client is not None and db is not None:
        return db

    if not Config.MONGO_URI:
        raise ValueError("MONGO_URI is missing from environment variables")

    try:
        new_client = MongoClient(
            Config.MONGO_URI,
            serverSelectionTimeoutMS=5000
        )

        new_client.admin.command("ping")
        new_db = new_client[Config.MONGO_DB]

        existing_collections = set(new_db.list_collection_names())
        for collection in COLLECTIONS:
            if collection not in existing_collections:
                new_db.create_collection(collection)

        client = new_client
        db = new_db
    except PyMongoError:
        client = None
        db = None
        logger.exception("Failed to connect to MongoDB")
        raise

    logger.info("MongoDB connected and TrustBreaker collections initialized")
    return db



def insert_document(collection_name, document):
    if db is None:
        raise ConnectionError("Database is not connected")

    if collection_name not in COLLECTIONS:
        raise ValueError("Invalid collection name")

    result = db[collection_name].insert_one(document)

    return str(result.inserted_id)


def find_documents(collection_name, query=None):
    if db is None:
        raise ConnectionError("Database is not connected")

    if collection_name not in COLLECTIONS:
        raise ValueError("Invalid collection name")

    if query is None:
        query = {}

    return list(db[collection_name].find(query))


def find_document(collection_name, query):
    if db is None:
        raise ConnectionError("Database is not connected")

    if collection_name not in COLLECTIONS:
        raise ValueError("Invalid collection name")

    return db[collection_name].find_one(query)

def update_document(collection_name, query, update):
    if db is None:
        raise ConnectionError("Database is not connected")

    if collection_name not in COLLECTIONS:
        raise ValueError("Invalid collection name")

    result = db[collection_name].update_one(query, update)

    return result.modified_count


from pymongo import MongoClient
from config import Config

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

    if not Config.MONGO_URI:
        raise ValueError("MONGO_URI is missing from environment variables")

    client = MongoClient(
        Config.MONGO_URI,
        serverSelectionTimeoutMS=5000
    )

    client.admin.command("ping")
    db = client[Config.MONGO_DB]

    for collection in COLLECTIONS:
        if collection not in db.list_collection_names():
            db.create_collection(collection)

    print("MongoDB connected successfully!")
    print("All TrustBreaker collections initialized!")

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

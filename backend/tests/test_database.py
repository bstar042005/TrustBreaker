import pytest
from pymongo.errors import ConnectionFailure

import app as app_module
from app.utils import database


def test_connect_db_missing_uri(monkeypatch):
    monkeypatch.setattr(database, "client", None)
    monkeypatch.setattr(database, "db", None)
    monkeypatch.setattr(database.Config, "MONGO_URI", None)

    with pytest.raises(ValueError, match="MONGO_URI is missing"):
        database.connect_db()


def test_connect_db_initializes_and_reuses_connection(monkeypatch):
    created_clients = []
    created_collections = []

    class FakeAdmin:
        def command(self, name):
            assert name == "ping"
            return {"ok": 1}

    class FakeDB:
        def list_collection_names(self):
            return ["test_executions"]

        def create_collection(self, name):
            created_collections.append(name)

    class FakeMongoClient:
        def __init__(self, uri, serverSelectionTimeoutMS=5000):
            created_clients.append((uri, serverSelectionTimeoutMS))
            self.admin = FakeAdmin()

        def __getitem__(self, name):
            return FakeDB()

    monkeypatch.setattr(database, "client", None)
    monkeypatch.setattr(database, "db", None)
    monkeypatch.setattr(database.Config, "MONGO_URI", "mongodb://localhost:27017")
    monkeypatch.setattr(database.Config, "MONGO_DB", "trustbreaker_test")
    monkeypatch.setattr(database, "MongoClient", FakeMongoClient)

    first_db = database.connect_db()
    second_db = database.connect_db()

    assert first_db is second_db
    assert len(created_clients) == 1
    assert "test_executions" not in created_collections
    assert "failure_records" in created_collections


def test_connect_db_resets_state_on_connection_failure(monkeypatch):
    class FailingAdmin:
        def command(self, name):
            raise ConnectionFailure("connection refused")

    class FailingMongoClient:
        def __init__(self, uri, serverSelectionTimeoutMS=5000):
            self.admin = FailingAdmin()

    monkeypatch.setattr(database, "client", None)
    monkeypatch.setattr(database, "db", None)
    monkeypatch.setattr(database.Config, "MONGO_URI", "mongodb://invalid-host:27017")
    monkeypatch.setattr(database, "MongoClient", FailingMongoClient)

    with pytest.raises(ConnectionFailure):
        database.connect_db()

    assert database.client is None
    assert database.db is None


def test_create_app_calls_connect_db_by_default(monkeypatch):
    calls = []
    monkeypatch.setattr(app_module, "connect_db", lambda: calls.append("connected"))

    flask_app = app_module.create_app()

    assert flask_app is not None
    assert calls == ["connected"]


def test_create_app_propagates_db_error(monkeypatch):
    def fail_connect():
        raise ValueError("MONGO_URI is missing")

    monkeypatch.setattr(app_module, "connect_db", fail_connect)

    with pytest.raises(ValueError, match="MONGO_URI is missing"):
        app_module.create_app()

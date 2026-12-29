"""Idempotent seeder for loading data/benchmark_v1.json into MongoDB."""

import json
import os
from app.utils.database import connect_db


def seed_benchmarks(json_path=None):
    if json_path is None:
        repo_root = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..")
        )
        json_path = os.path.join(repo_root, "data", "benchmark_v1.json")

    with open(json_path, encoding="utf-8") as f:
        items = json.load(f)

    db = connect_db()
    collection = db["benchmark_items"]
    inserted = 0
    updated = 0

    for item in items:
        item_id = item.get("item_id")
        if not item_id:
            raise ValueError("Benchmark item missing required 'item_id'")
        result = collection.update_one(
            {"item_id": item_id},
            {"$set": item},
            upsert=True,
        )
        if result.upserted_id is not None:
            inserted += 1
        elif result.modified_count > 0:
            updated += 1

    return {"total": len(items), "inserted": inserted, "updated": updated}


if __name__ == "__main__":
    summary = seed_benchmarks()
    print(f"Seeded benchmarks: {summary}")

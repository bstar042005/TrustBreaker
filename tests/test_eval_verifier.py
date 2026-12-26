import json
import pathlib
from backend.benchmark.eval_verifier import LABELS, compute_metrics, evaluate, wilson_interval

ROOT = pathlib.Path(__file__).resolve().parents[1]
EVAL_SET = json.loads((ROOT / "data" / "verifier_eval_set.json").read_text(encoding="utf-8"))
DEV_SET = json.loads((ROOT / "data" / "benchmark_v1.json").read_text(encoding="utf-8"))

REQUIRED = {
    "eval_id",
    "language",
    "expected_answer",
    "tolerance",
    "response_text",
    "human_label",
    "reviewed_by",
    "notes",
}


def test_eval_set_size_and_schema():
    assert 60 <= len(EVAL_SET) <= 100
    ids = [it["eval_id"] for it in EVAL_SET]
    assert len(set(ids)) == len(EVAL_SET)
    for it in EVAL_SET:
        assert set(it) == REQUIRED
        assert it["language"] in ("en", "hi", "hinglish")
        assert it["human_label"] in LABELS


def test_eval_set_separate_from_dev_set():
    dev_ids = {it["item_id"] for it in DEV_SET}
    eval_ids = {it["eval_id"] for it in EVAL_SET}
    assert dev_ids.isdisjoint(eval_ids)


def test_wilson_interval_known_values():
    empty = wilson_interval(0, 0)
    assert empty["rate"] is None and empty["lower"] is None and empty["upper"] is None

    ci = wilson_interval(8, 50)
    assert abs(ci["rate"] - 0.16) < 1e-9
    assert 0.08 < ci["lower"] < 0.09
    assert 0.28 < ci["upper"] < 0.29

    full = wilson_interval(10, 10)
    assert full["rate"] == 1.0 and full["upper"] == 1.0 and 0.7 < full["lower"] < 0.8


def test_compute_metrics_confusion_matrix():
    matrix = [
        [8, 1, 1],
        [0, 9, 1],
        [0, 2, 8],
    ]
    m = compute_metrics(list(LABELS), matrix)
    assert m["total"] == 30
    assert m["correct"] == 25
    assert abs(m["accuracy_ci"]["rate"] - 25 / 30) < 1e-9
    pass_row = m["per_class"][0]
    assert pass_row["precision"] == 1.0
    assert abs(pass_row["recall"] - 0.8) < 1e-9
    assert abs(pass_row["f1"] - (2 * 1.0 * 0.8 / 1.8)) < 1e-9


def test_evaluate_is_reproducible_and_matches_schema():
    res1 = evaluate(EVAL_SET)
    res2 = evaluate(EVAL_SET)
    assert res1 == res2
    assert res1["labelled_items"] == len(EVAL_SET)
    assert res1["is_mock"] is False
    assert res1["confusion_matrix"]["labels"] == list(LABELS)
    total_cells = sum(sum(row) for row in res1["confusion_matrix"]["matrix"])
    assert total_cells == len(EVAL_SET)

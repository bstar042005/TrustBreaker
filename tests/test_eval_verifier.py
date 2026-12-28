import json
import pathlib
from backend.benchmark.eval_verifier import (
    APP_VERIFIER_PATH,
    APP_VERIFIER_REL_PATH,
    APP_VERIFY,
    LABELS,
    compute_metrics,
    evaluate,
    wilson_interval,
)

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

    # Content-level separation: no eval response duplicates a dev prompt verbatim
    dev_prompts = {it["prompt"].strip().lower() for it in DEV_SET}
    eval_responses = {it["response_text"].strip().lower() for it in EVAL_SET if it["response_text"].strip()}
    assert dev_prompts.isdisjoint(eval_responses)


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


def test_uses_application_verifier():
    assert APP_VERIFIER_PATH.exists()
    assert APP_VERIFIER_REL_PATH == "backend/app/verifiers/math_sympy.py"
    # App verifier uniquely handles missing expected_answer without raising KeyError
    missing = APP_VERIFY("Answer: 10", {})
    assert missing["verdict"] == "UNVERIFIABLE"
    assert missing["comparison"] == "missing_expected_answer"
    res = evaluate(EVAL_SET)
    assert res["verifier_path"] == "backend/app/verifiers/math_sympy.py"


def test_pending_labels_are_marked_provisional():
    pending_sample = [{**EVAL_SET[0], "reviewed_by": "pending"}]
    res = evaluate(pending_sample)
    assert res["pending_items"] == 1
    assert res["reviewed_items"] == 0
    assert res["is_provisional"] is True
    assert res["metrics_status"] == "provisional"
    assert res["human_reviewed_metrics"] is None


def test_eval_set_is_human_reviewed():
    res = evaluate(EVAL_SET)
    assert res["reviewed_items"] == len(EVAL_SET)
    assert res["pending_items"] == 0
    assert res["is_provisional"] is False
    assert res["metrics_status"] == "human_reviewed"
    assert res["human_reviewed_metrics"]["total"] == len(EVAL_SET)


def test_reviewed_and_pending_records_counted_separately():
    sample = [
        {
            "eval_id": "t-1",
            "language": "en",
            "expected_answer": "10",
            "tolerance": "0",
            "response_text": "Answer: 10",
            "human_label": "PASS",
            "reviewed_by": "Megha",
            "notes": "",
        },
        {
            "eval_id": "t-2",
            "language": "en",
            "expected_answer": "10",
            "tolerance": "0",
            "response_text": "Answer: 11",
            "human_label": "FAIL",
            "reviewed_by": "pending",
            "notes": "",
        },
    ]
    res = evaluate(sample)
    assert res["labelled_items"] == 2
    assert res["reviewed_items"] == 1
    assert res["pending_items"] == 1
    assert res["is_provisional"] is True
    assert res["human_reviewed_metrics"]["total"] == 1
    assert res["human_reviewed_metrics"]["correct"] == 1

    all_reviewed = [{**sample[0]}, {**sample[1], "reviewed_by": "bstar042005"}]
    rev_res = evaluate(all_reviewed)
    assert rev_res["reviewed_items"] == 2
    assert rev_res["pending_items"] == 0
    assert rev_res["is_provisional"] is False
    assert rev_res["metrics_status"] == "human_reviewed"


def test_evaluate_is_reproducible_and_matches_schema():
    res1 = evaluate(EVAL_SET)
    res2 = evaluate(EVAL_SET)
    assert res1 == res2
    assert res1["labelled_items"] == len(EVAL_SET)
    assert res1["is_mock"] is False
    assert res1["confusion_matrix"]["labels"] == list(LABELS)
    total_cells = sum(sum(row) for row in res1["confusion_matrix"]["matrix"])
    assert total_cells == len(EVAL_SET)

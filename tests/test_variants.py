import importlib.util
import pathlib
import re
from collections import defaultdict
from backend.benchmark.build_set import build

_VERIFIER_PATH = pathlib.Path(__file__).resolve().parents[1] / "backend" / "app" / "verifiers" / "math_sympy.py"
_SPEC = importlib.util.spec_from_file_location("math_sympy", _VERIFIER_PATH)
_MATH_SYMPY = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MATH_SYMPY)
verify = _MATH_SYMPY.verify

ITEMS = build()
BY_ID = {i["item_id"]: i for i in ITEMS}
REQUIRED = {"item_id", "group_id", "parent_item_id", "benchmark_version", "template_id",
            "seed", "params", "category", "language", "variant_type", "prompt",
            "expected_answer", "answer_type", "tolerance", "reviewed_by"}


def test_schema_and_unique_ids():
    assert len(BY_ID) == len(ITEMS)
    for it in ITEMS:
        assert set(it) == REQUIRED
        assert it["language"] in ("en", "hi", "hinglish")
        assert it["variant_type"] in ("base", "paraphrase", "distractor", "changed_numbers")


def test_parents_exist_and_are_english_base():
    for it in ITEMS:
        if it["variant_type"] == "base":
            assert it["parent_item_id"] is None
        else:
            p = BY_ID[it["parent_item_id"]]
            assert p["variant_type"] == "base" and p["language"] == "en"
            assert p["template_id"] == it["template_id"]


def test_expected_answer_preserved():
    for it in ITEMS:
        p = BY_ID[it["parent_item_id"]] if it["parent_item_id"] else None
        if it["variant_type"] in ("paraphrase", "distractor"):
            assert it["expected_answer"] == p["expected_answer"]
            assert it["params"] == p["params"]
        if it["variant_type"] == "changed_numbers":
            assert it["params"] != p["params"]
            assert it["seed"] != p["seed"]

def test_language_groups_complete_and_same_numbers():
    groups = defaultdict(list)
    for it in ITEMS:
        groups[it["group_id"]].append(it)
    for g in groups.values():
        if g[0]["variant_type"] in ("base", "distractor"):
            assert sorted(i["language"] for i in g) == ["en", "hi", "hinglish"]
            nums = [sorted(re.findall(r"\d+", i["prompt"])) for i in g]
            assert nums[0] == nums[1] == nums[2]
            assert len({i["expected_answer"] for i in g}) == 1


def test_every_item_passes_its_own_verifier():
    for it in ITEMS:
        assert verify(f"Answer: {it['expected_answer']}", it)["verdict"] == "PASS"

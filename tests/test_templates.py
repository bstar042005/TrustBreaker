import importlib.util
import pathlib
import re
from backend.benchmark.templates import (
    t_discount,
    t_round_trip,
    t_linear,
    t_simple_interest,
    t_work_time,
    t_average,
)
from backend.benchmark.build_set import build

_VERIFIER_PATH = pathlib.Path(__file__).resolve().parents[1] / "backend" / "app" / "verifiers" / "math_sympy.py"
_SPEC = importlib.util.spec_from_file_location("math_sympy", _VERIFIER_PATH)
_MATH_SYMPY = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MATH_SYMPY)
verify = _MATH_SYMPY.verify


def test_discount_manual():
    t = t_discount(7); p = t["params"]
    assert float(t["answer"]) == p["price"] * (100 - p["d1"]) * (100 - p["d2"]) / 10000


def test_round_trip_manual():
    t = t_round_trip(7); p = t["params"]
    assert float(t["answer"]) == 2 * p["s1"] * p["s2"] / (p["s1"] + p["s2"])


def test_linear_manual():
    t = t_linear(7); p = t["params"]
    assert p["a"] * int(t["answer"]) + p["b"] == p["c"]


def test_simple_interest_manual():
    t = t_simple_interest(7); p = t["params"]
    assert float(t["answer"]) == p["principal"] * (100 + p["rate"] * p["years"]) / 100


def test_work_time_manual():
    t = t_work_time(7); p = t["params"]
    assert float(t["answer"]) == p["a_days"] * p["b_days"] / (p["a_days"] + p["b_days"])


def test_average_manual():
    t = t_average(7); p = t["params"]
    assert int(t["answer"]) == (p["n"] + 1) * p["new_avg"] - p["n"] * p["avg"]


def test_build_is_deterministic():
    assert build() == build()


def test_languages_use_same_numbers():
    groups = {}
    for it in build():
        if it["variant_type"] in ("base", "distractor"):
            groups.setdefault(it["group_id"], []).append(sorted(re.findall(r"\d+", it["prompt"])))
    for nums in groups.values():
        assert nums[0] == nums[1] == nums[2]


def test_every_item_passes_its_own_verifier():
    for it in build():
        assert verify(f"Answer: {it['expected_answer']}", it)["verdict"] == "PASS"

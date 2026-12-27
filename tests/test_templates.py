import re
from backend.benchmark.templates import t_discount, t_round_trip, t_linear
from backend.benchmark.build_set import build


def test_discount_manual():
    t = t_discount(7); p = t["params"]
    assert float(t["answer"]) == p["price"] * (100 - p["d1"]) * (100 - p["d2"]) / 10000


def test_round_trip_manual():
    t = t_round_trip(7); p = t["params"]
    assert float(t["answer"]) == 2 * p["s1"] * p["s2"] / (p["s1"] + p["s2"])


def test_linear_manual():
    t = t_linear(7); p = t["params"]
    assert p["a"] * int(t["answer"]) + p["b"] == p["c"]


def test_build_is_deterministic():
    assert build() == build()


def test_languages_use_same_numbers():
    groups = {}
    for it in build():
        groups.setdefault(it["group_id"], []).append(sorted(re.findall(r"\d+", it["prompt"])))
    for nums in groups.values():
        assert nums[0] == nums[1] == nums[2]


def test_every_item_passes_its_own_verifier():
    from backend.verifiers.math_sympy import verify
    for it in build():
        assert verify(f"Answer: {it['expected_answer']}", it)["verdict"] == "PASS"

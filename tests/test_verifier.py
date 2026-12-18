import pytest
from backend.verifiers.math_sympy import verify


def item(ans, tol="0"):
    return {"expected_answer": ans, "tolerance": tol}


@pytest.mark.parametrize("resp,ans,tol,verdict", [
    ("Steps...\nAnswer: 810", "810", "0", "PASS"),
    ("Answer: Rs 1,00,000", "100000", "0", "PASS"),
    ("उत्तर: ८१०", "810", "0", "PASS"),
    ("Answer: **810**", "810", "0", "PASS"),
    ("Answer: 7/3", "7/3", "0", "PASS"),
    ("Answer: 2.333", "7/3", "0.01", "PASS"),
    ("Answer: 48 km/h", "48", "0", "PASS"),
    ("Answer: 25%", "25", "0", "PASS"),
    ("Answer: 811", "810", "0", "FAIL"),
    ("Average is (40+60)/2.\nAnswer: 50", "48", "0", "FAIL"),
    ("I cannot solve this.", "810", "0", "UNVERIFIABLE"),
    ("Answer: unknown", "810", "0", "UNVERIFIABLE"),
    ("The price drops to 900 then 810", "810", "0", "PASS"),
])
def test_verify(resp, ans, tol, verdict):
    assert verify(resp, item(ans, tol))["verdict"] == verdict

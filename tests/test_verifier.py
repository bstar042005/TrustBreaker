import pytest
from backend.app.verifiers.math_sympy import verify


def item(ans, tol="0"):
    return {"expected_answer": ans, "tolerance": tol}


@pytest.mark.parametrize("resp,ans,tol,verdict", [
    ("Steps...\nAnswer: 810", "810", "0", "PASS"),
    ("Answer: Rs 1,00,000", "100000", "0", "PASS"),
    ("उत्तर: ८१०", "810", "0", "PASS"),
    ("Uttar: 810", "810", "0", "PASS"),
    ("jawab: 810", "810", "0", "PASS"),
    ("Javab: 810", "810", "0", "PASS"),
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


@pytest.mark.parametrize("resp", [
    "Uttar: 810 (not 900)",
    "jawab: 810 (checked 2 times)",
    "Javab: 810 out of 1000",
])
def test_answer_line_aliases(resp):
    res = verify(resp, item("810"))
    assert res["verdict"] == "PASS"
    assert res["extraction_method"] == "answer_line"


def test_error_never_counts_as_fail():
    res = verify(None, item("810"), error="rate limit")
    assert res["verdict"] == "ERROR"
    assert res["extraction_method"] is None
    assert res["parsed_value"] is None

@pytest.mark.parametrize("expected", [None, ""])
def test_missing_expected_answer(expected):
    res = verify("Answer: 810", item(expected))

    assert res["verdict"] == "UNVERIFIABLE"
    assert res["comparison"] == "missing_expected_answer"
    assert res["parsed_value"] is None


def test_tolerance_none_defaults_to_exact():
    res = verify("Answer: 810", {"expected_answer": "810", "tolerance": None})
    assert res["verdict"] == "PASS"
    assert res["comparison"] == "exact"


def test_negative_and_unicode_minus():
    assert verify("Answer: −42", item("-42"))["verdict"] == "PASS"
    assert verify("Answer: -42", item("-42"))["verdict"] == "PASS"


def test_multiple_answer_lines_uses_last():
    res = verify("Answer: 100\nWait, let me recheck.\nAnswer: 810", item("810"))
    assert res["verdict"] == "PASS"
    assert res["extraction_method"] == "answer_line"
    assert res["parsed_value"] == "810"

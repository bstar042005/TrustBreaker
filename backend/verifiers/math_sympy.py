import re
import sympy as sp

DEVANAGARI = str.maketrans("०१२३४५६७८९", "0123456789")

ANSWER_RE = re.compile(
    r"(?:answer|उत्तर|uttar|jawab|javab)\s*[:：]\s*(.*)",
    re.I
)

NUM_RE = re.compile(r"-?\d+(?:\.\d+)?(?:\s*/\s*\d+)?")


def _clean(s):
    s = s.translate(DEVANAGARI).replace("−", "-").replace("*", "")
    return re.sub(r"(?<=\d),(?=\d)", "", s)


def _numbers(s):
    return [n.replace(" ", "") for n in NUM_RE.findall(_clean(s))]


def verify(response_text, item, error=None):
    out = {
        "verdict": "UNVERIFIABLE",
        "parsed_value": None,
        "normalised_value": None,
        "expected": item.get("expected_answer"),
        "comparison": "no_answer",
        "extraction_method": None
    }

    # Provider or execution error
    if error:
        out["verdict"] = "ERROR"
        return out

    # Handle missing or empty expected answer
    if not item.get("expected_answer"):
        out["comparison"] = "missing_expected_answer"
        return out

    text = response_text or ""

    # First try to extract a number from the Answer line
    lines = ANSWER_RE.findall(text)
    nums = _numbers(lines[-1]) if lines else []

    method = "answer_line"

    # If no number is found on the Answer line,
    # extract the last number from the full response
    if not nums:
        nums = _numbers(text)
        method = "last_number"
        raw = nums[-1] if nums else None
    else:
        raw = nums[0]

    if raw is None:
        return out

    out["parsed_value"] = raw
    out["normalised_value"] = raw
    out["extraction_method"] = method

    # Compare extracted answer with expected answer
    got = sp.Rational(raw)
    want = sp.Rational(item["expected_answer"])
    tol = sp.Rational(item.get("tolerance", "0"))

    if got == want:
        out["verdict"] = "PASS"
        out["comparison"] = "exact"

    elif tol > 0 and abs(got - want) <= tol:
        out["verdict"] = "PASS"
        out["comparison"] = "within_tolerance"

    else:
        out["verdict"] = "FAIL"
        out["comparison"] = "mismatch"

    return out
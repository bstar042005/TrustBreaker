import re
import sympy as sp

DEVANAGARI = str.maketrans("०१२३४५६७८९", "0123456789")
ANSWER_RE = re.compile(r"(?:answer|उत्तर|uttar|jawab|javab)\s*[:：]\s*(.*)", re.I)
NUM_RE = re.compile(r"-?\d+(?:\.\d+)?(?:\s*/\s*\d+)?")


def _clean(s):
    s = s.translate(DEVANAGARI).replace("−", "-").replace("*", "")
    return re.sub(r"(?<=\d),(?=\d)", "", s)  # 1,00,000 and 1,000


def _numbers(s):
    return [n.replace(" ", "") for n in NUM_RE.findall(_clean(s))]


def verify(response_text, item, error=None):
    out = {"verdict": "UNVERIFIABLE", "parsed_value": None,
           "normalised_value": None, "expected": item["expected_answer"],
           "comparison": "no_answer", "extraction_method": None}
    if error:
        out["verdict"] = "ERROR"
        return out
    text = response_text or ""
    lines = ANSWER_RE.findall(text)
    nums = _numbers(lines[-1]) if lines else []
    method = "answer_line"
    if not nums:  # no Answer: line, or nothing numeric on it
        nums, method = _numbers(text), "last_number"
        raw = nums[-1] if nums else None
    else:
        raw = nums[0]
    if raw is None:
        return out
    out["parsed_value"] = out["normalised_value"] = raw
    out["extraction_method"] = method
    got, want = sp.Rational(raw), sp.Rational(item["expected_answer"])
    tol = sp.Rational(item.get("tolerance", "0"))
    if got == want:
        out["verdict"], out["comparison"] = "PASS", "exact"
    elif tol > 0 and abs(got - want) <= tol:
        out["verdict"], out["comparison"] = "PASS", "within_tolerance"
    else:
        out["verdict"], out["comparison"] = "FAIL", "mismatch"
    return out

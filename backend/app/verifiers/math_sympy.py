import re
import sympy as sp

# Convert Devanagari digits into English digits
DEVANAGARI = str.maketrans(
    "\u0966\u0967\u0968\u0969\u096a\u096b\u096c\u096d\u096e\u096f",
    "0123456789"
)

# Supports Answer, उत्तर, Uttar, jawab and Javab
ANSWER_RE = re.compile(
    r"(?:answer|\u0909\u0924\u094d\u0924\u0930|uttar|jawab|javab)\s*[:\uFF1A]\s*(.*)",
    re.I
)

NUM_RE = re.compile(r"-?\d+(?:\.\d+)?(?:\s*/\s*\d+)?")


def _clean(s):
    s = s.translate(DEVANAGARI)
    s = s.replace("\u2212", "-").replace("*", "")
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

    if error:
        out["verdict"] = "ERROR"
        return out

    if not item.get("expected_answer"):
        out["comparison"] = "missing_expected_answer"
        return out

    text = response_text or ""

    lines = ANSWER_RE.findall(text)
    nums = _numbers(lines[-1]) if lines else []

    method = "answer_line"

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

    got = sp.Rational(raw)
    want = sp.Rational(item["expected_answer"])
    tolerance = item.get("tolerance")
    tol = sp.Rational(tolerance if tolerance is not None else "0")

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
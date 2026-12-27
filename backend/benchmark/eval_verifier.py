import importlib.util
import json
import math
import pathlib

LABELS = ("PASS", "FAIL", "UNVERIFIABLE")
DEFAULT_Z = 1.96
APP_VERIFIER_REL_PATH = "backend/app/verifiers/math_sympy.py"
APP_VERIFIER_PATH = pathlib.Path(__file__).resolve().parents[2] / APP_VERIFIER_REL_PATH


def _load_app_verifier():
    """Load the application verifier directly to avoid Flask init side effects."""
    spec = importlib.util.spec_from_file_location("app_math_sympy", APP_VERIFIER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.verify


APP_VERIFY = _load_app_verifier()


def is_human_reviewed(item):
    reviewer = (item.get("reviewed_by") or "").strip().lower()
    return bool(reviewer) and reviewer != "pending"


def wilson_interval(k, n, z=DEFAULT_Z):
    """Compute Wilson score 95% confidence interval for proportion k / n."""
    if n <= 0:
        return {"k": 0, "n": 0, "rate": None, "lower": None, "upper": None}
    k = max(0, min(k, n))
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half_width = (z * math.sqrt((p * (1.0 - p)) / n + z2 / (4.0 * n * n))) / denom
    return {
        "k": k,
        "n": n,
        "rate": p,
        "lower": max(0.0, center - half_width),
        "upper": min(1.0, center + half_width),
    }


def compute_metrics(labels, matrix):
    """Compute confusion-matrix metrics (precision, recall, F1, Wilson 95% CIs)."""
    size = len(labels)
    total = sum(matrix[i][j] for i in range(size) for j in range(size))
    correct = sum(matrix[i][i] for i in range(size))

    per_class = []
    for idx, label in enumerate(labels):
        tp = matrix[idx][idx]
        support = sum(matrix[idx][j] for j in range(size))
        predicted = sum(matrix[j][idx] for j in range(size))
        precision = tp / predicted if predicted > 0 else None
        recall = tp / support if support > 0 else None
        f1 = (
            (2.0 * precision * recall) / (precision + recall)
            if precision is not None and recall is not None and (precision + recall) > 0
            else None
        )
        per_class.append({
            "label": label,
            "support": support,
            "predicted": predicted,
            "tp": tp,
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "precision_ci": wilson_interval(tp, predicted),
            "recall_ci": wilson_interval(tp, support),
        })

    return {
        "total": total,
        "correct": correct,
        "accuracy_ci": wilson_interval(correct, total),
        "per_class": per_class,
    }


def _score_subset(eval_items, verifier_fn):
    idx_by_label = {label: i for i, label in enumerate(LABELS)}
    matrix = [[0] * len(LABELS) for _ in LABELS]
    disagreements = []

    for item in eval_items:
        human = item["human_label"]
        result = verifier_fn(item["response_text"], item)
        pred = result["verdict"]
        matrix[idx_by_label[human]][idx_by_label[pred]] += 1
        if human != pred:
            disagreements.append({
                "eval_id": item["eval_id"],
                "language": item["language"],
                "human_label": human,
                "predicted": pred,
                "parsed_value": result["parsed_value"],
                "expected_answer": item["expected_answer"],
                "extraction_method": result["extraction_method"],
                "reviewed_by": item.get("reviewed_by", "pending"),
                "notes": item.get("notes", ""),
            })

    return matrix, compute_metrics(list(LABELS), matrix), disagreements


def evaluate(eval_items, verifier_fn=None):
    """Run verifier_fn (defaults to app verifier) over eval_items."""
    using_app_verifier = verifier_fn is None
    fn = APP_VERIFY if using_app_verifier else verifier_fn

    reviewed_subset = [it for it in eval_items if is_human_reviewed(it)]
    pending_count = len(eval_items) - len(reviewed_subset)
    is_provisional = pending_count > 0

    matrix, metrics, disagreements = _score_subset(eval_items, fn)

    human_reviewed_metrics = None
    if reviewed_subset:
        rev_matrix, rev_metrics, _ = _score_subset(reviewed_subset, fn)
        human_reviewed_metrics = {
            "confusion_matrix": {"labels": list(LABELS), "matrix": rev_matrix},
            **rev_metrics,
        }

    return {
        "labelled_items": len(eval_items),
        "reviewed_items": len(reviewed_subset),
        "pending_items": pending_count,
        "metrics_status": "provisional" if is_provisional else "human_reviewed",
        "is_provisional": is_provisional,
        "verifier_path": APP_VERIFIER_REL_PATH if using_app_verifier else getattr(fn, "__module__", "custom"),
        "dataset_split": "Held-out evaluation set (separate from benchmark_v1.json)",
        "is_mock": False,
        "confusion_matrix": {
            "labels": list(LABELS),
            "matrix": matrix,
        },
        **metrics,
        "human_reviewed_metrics": human_reviewed_metrics,
        "disagreements": disagreements,
    }


def _fmt_pct(value):
    return f"{value * 100:.1f}%" if value is not None else "n/a"


if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parents[2]
    eval_path = root / "data" / "verifier_eval_set.json"
    out_path = root / "data" / "verifier_eval_results.json"
    items = json.loads(eval_path.read_text(encoding="utf-8"))
    summary = evaluate(items)
    out_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    acc = summary["accuracy_ci"]
    status_note = (
        "PROVISIONAL (contains pending unreviewed labels)"
        if summary["is_provisional"]
        else "HUMAN-REVIEWED"
    )
    print(f"Evaluated {summary['labelled_items']} items -> {out_path}")
    print(f"Verifier: {summary['verifier_path']}")
    print(
        f"Status: {status_note} "
        f"[reviewed={summary['reviewed_items']}, pending={summary['pending_items']}]"
    )
    print(
        f"Overall agreement: {_fmt_pct(acc['rate'])} "
        f"({acc['k']}/{acc['n']}, 95% CI: {_fmt_pct(acc['lower'])}-{_fmt_pct(acc['upper'])})"
    )
    print("Per-class metrics:")
    for row in summary["per_class"]:
        print(
            f"  {row['label']:13s} support={row['support']:2d} pred={row['predicted']:2d} "
            f"P={_fmt_pct(row['precision'])} R={_fmt_pct(row['recall'])} F1={_fmt_pct(row['f1'])}"
        )
    print(f"Disagreements: {len(summary['disagreements'])}")

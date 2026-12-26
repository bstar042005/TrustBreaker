import json
import math
import pathlib
from backend.verifiers.math_sympy import verify

LABELS = ("PASS", "FAIL", "UNVERIFIABLE")
DEFAULT_Z = 1.96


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


def evaluate(eval_items, verifier_fn=verify):
    """Run verifier_fn over eval_items and return full evaluation summary."""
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
                "notes": item.get("notes", ""),
            })

    metrics = compute_metrics(list(LABELS), matrix)
    return {
        "labelled_items": len(eval_items),
        "dataset_split": "Held-out evaluation set (separate from benchmark_v1.json)",
        "is_mock": False,
        "confusion_matrix": {
            "labels": list(LABELS),
            "matrix": matrix,
        },
        **metrics,
        "disagreements": disagreements,
    }


if __name__ == "__main__":
    eval_path = pathlib.Path("data/verifier_eval_set.json")
    out_path = pathlib.Path("data/verifier_eval_results.json")
    items = json.loads(eval_path.read_text(encoding="utf-8"))
    summary = evaluate(items)
    out_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    acc = summary["accuracy_ci"]
    print(f"Evaluated {summary['labelled_items']} items -> {out_path}")
    print(
        f"Overall agreement: {acc['rate'] * 100:.1f}% "
        f"({acc['k']}/{acc['n']}, 95% CI: {acc['lower'] * 100:.1f}%-{acc['upper'] * 100:.1f}%)"
    )
    print("Per-class metrics:")
    for row in summary["per_class"]:
        print(
            f"  {row['label']:13s} support={row['support']:2d} pred={row['predicted']:2d} "
            f"P={row['precision'] * 100:.1f}% R={row['recall'] * 100:.1f}% F1={row['f1'] * 100:.1f}%"
        )
    print(f"Disagreements: {len(summary['disagreements'])}")

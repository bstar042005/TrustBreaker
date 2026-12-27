import json
import pathlib
from backend.benchmark.templates import TEMPLATES, FORMAT

VERSION = "v1.0"
SEEDS = [7]
LANGS = ("en", "hi", "hinglish")


def build():
    items = []
    for fn in TEMPLATES:
        for seed in SEEDS:
            t = fn(seed)
            gid = f"{VERSION}-{t['template_id']}-s{seed}"
            ans = t["answer"]
            for lang in LANGS:
                items.append({
                    "item_id": f"{gid}-{lang}-base",
                    "group_id": gid,
                    "parent_item_id": None,
                    "benchmark_version": VERSION,
                    "template_id": t["template_id"],
                    "seed": seed,
                    "params": t["params"],
                    "category": "maths",
                    "language": lang,
                    "variant_type": "base",
                    "prompt": f"{t['text'][lang]} {FORMAT[lang]}",
                    "expected_answer": str(ans),
                    "answer_type": "integer" if ans.q == 1 else "rational",
                    "tolerance": "0",
                    "reviewed_by": "pending",
                })
    return items


if __name__ == "__main__":
    out = pathlib.Path("data/benchmark_v1.json")
    out.write_text(json.dumps(build(), ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {len(build())} items to {out}")

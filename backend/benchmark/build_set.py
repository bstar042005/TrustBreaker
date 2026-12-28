import json
import pathlib
from backend.benchmark.templates import TEMPLATES, FORMAT

VERSION = "v1.0"
SEEDS = [7]  # final seed list is decided before the first full run
LANGS = ("en", "hi", "hinglish")
VARIANT_LANGS = {"base": LANGS, "distractor": LANGS,
                 "paraphrase": ("en",), "changed_numbers": ("en",)}


def _body(t, lang, variant):
    if variant == "paraphrase":
        return t["paraphrase"][lang]
    if variant == "distractor":
        return f"{t['ctx'][lang]} {t['distractor'][lang]} {t['q'][lang]}"
    return f"{t['ctx'][lang]} {t['q'][lang]}"


def _item(t, stem, seed, lang, variant, parent):
    ans = t["answer"]
    return {
        "item_id": f"{stem}-{lang}-{variant}",
        "group_id": stem if variant == "base" else f"{stem}-{variant}",
        "parent_item_id": parent,
        "benchmark_version": VERSION,
        "template_id": t["template_id"],
        "seed": seed,
        "params": t["params"],
        "category": "maths",
        "language": lang,
        "variant_type": variant,
        "prompt": f"{_body(t, lang, variant)} {FORMAT[lang]}",
        "expected_answer": str(ans),
        "answer_type": "integer" if ans.q == 1 else "rational",
        "tolerance": "0",
        "reviewed_by": "bstar042005, reocodes-51",
    }


def _other_seed(fn, seed, params):
    s = seed + 1000
    while fn(s)["params"] == params:
        s += 1
    return s


def build():
    items = []
    for fn in TEMPLATES:
        for seed in SEEDS:
            t = fn(seed)
            stem = f"{VERSION}-{t['template_id']}-s{seed}"
            parent = f"{stem}-en-base"
            for variant in ("base", "paraphrase", "distractor"):
                for lang in VARIANT_LANGS[variant]:
                    items.append(_item(t, stem, seed, lang, variant,
                                       None if variant == "base" else parent))
            seed2 = _other_seed(fn, seed, t["params"])
            t2 = fn(seed2)
            stem2 = f"{VERSION}-{t2['template_id']}-s{seed2}"
            for lang in VARIANT_LANGS["changed_numbers"]:
                it = _item(t2, stem2, seed2, lang, "changed_numbers", parent)
                items.append(it)
    return items


if __name__ == "__main__":
    out = pathlib.Path("data/benchmark_v1.json")
    items = build()
    out.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {len(items)} items to {out}")

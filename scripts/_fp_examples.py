# -*- coding: utf-8 -*-
"""看某维度的误报/漏报样例。用法：python scripts/_fp_examples.py 外观设计 [n]"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "algo"))

from core import aspect as aspect_mod  # noqa: E402


def main(dim, n=8):
    d = json.loads((ROOT / "algo" / "data" / "aspect_dict.json").read_text(encoding="utf-8"))
    code2dim = {f["code"]: x["name"] for x in d["dimensions"] for f in x["features"]}
    rows = [json.loads(l) for l in open(ROOT / "data/eval/aspects.jsonl", encoding="utf-8")]
    fp, fn = [], []
    for rec in rows:
        g = {a["feature_code"] for a in rec["aspects"]}
        found = aspect_mod.extract(rec["text"])
        p = {a["feature_code"] for a in found}
        for c in p - g:
            if code2dim.get(c) == dim:
                fp.append((rec["text"], c, [(a["word"], a["polarity"]) for a in found if a["feature_code"] == c]))
        for c in g - p:
            if code2dim.get(c) == dim:
                fn.append((rec["text"], c))
    print("=== 误报（系统有、标注没有）%d 条 ===" % len(fp))
    for t, c, hits in fp[:n]:
        print("  [%s] %s" % (c, hits), "|", t[:70])
    print("=== 漏报（标注有、系统没有）%d 条 ===" % len(fn))
    for t, c in fn[:n]:
        print("  [%s]" % c, "|", t[:70])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "外观设计", int(sys.argv[2]) if len(sys.argv) > 2 else 8)

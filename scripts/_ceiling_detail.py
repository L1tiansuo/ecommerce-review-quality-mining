# -*- coding: utf-8 -*-
"""把"无词面证据"的金标方面再拆一层：同维度有词但特性码不同 / 完全没有维度线索。

用法：python scripts/_ceiling_detail.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "algo"))
from core import aspect as aspect_mod  # noqa: E402

DICT = json.loads((ROOT / "algo" / "data" / "aspect_dict.json").read_text(encoding="utf-8"))
FEAT = {f["code"]: f for d in DICT["dimensions"] for f in d["features"]}
DIM_OF = {f["code"]: d["name"] for d in DICT["dimensions"] for f in d["features"]}
DIM_WORDS = {}
for d in DICT["dimensions"]:
    ws = []
    for f in d["features"]:
        ws += [f["name"]] + f["synonyms"]
    DIM_WORDS[d["name"]] = [w for w in ws if w]


def main():
    rows = [json.loads(l) for l in open(ROOT / "data/eval/aspects.jsonl", encoding="utf-8")]
    none_cue = same_dim = other = 0
    samples = {"none": [], "samdim": []}
    for rec in rows:
        text = rec["text"]
        pred = {a["feature_code"] for a in aspect_mod.extract(text)}
        for a in rec["aspects"]:
            c = a["feature_code"]
            if any(w and w in text for w in [FEAT[c]["name"]] + FEAT[c]["synonyms"]):
                continue  # 有本特性词面，属于"可达"
            if c in pred:
                continue
            dim = DIM_OF[c]
            if any(w in text for w in DIM_WORDS[dim]):
                same_dim += 1
                if len(samples["samdim"]) < 6:
                    samples["samdim"].append((FEAT[c]["name"], text[:40]))
            else:
                none_cue += 1
                if len(samples["none"]) < 6:
                    samples["none"].append((FEAT[c]["name"], text[:40]))
    total = none_cue + same_dim
    print("无本特性词面的金标方面共 %d 个：" % total)
    print("  A. 同维度有词、但归属到别的特性：%d（%.0f%%）—— 扩词表/调归属可救" % (same_dim, 100 * same_dim / total))
    print("  B. 整条评论没有任何该维度线索：%d（%.0f%%）—— 只有模型能救" % (none_cue, 100 * none_cue / total))
    print("\nA 类样例：")
    for n, t in samples["samdim"]:
        print("   [%s] %s" % (n, t))
    print("\nB 类样例：")
    for n, t in samples["none"]:
        print("   [%s] %s" % (n, t))


if __name__ == "__main__":
    main()

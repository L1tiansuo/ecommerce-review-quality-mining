# -*- coding: utf-8 -*-
"""估算词表法的召回天花板：金标方面里有多少在原文根本没有词面证据。

用法：python scripts/_ceiling.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys

sys.path.insert(0, str(ROOT / "algo"))
from core import aspect as aspect_mod  # noqa: E402

DICT = json.loads((ROOT / "algo" / "data" / "aspect_dict.json").read_text(encoding="utf-8"))
CODE2WORDS = {f["code"]: [f["name"]] + f["synonyms"] for d in DICT["dimensions"] for f in d["features"]}
CODE2NAME = {f["code"]: f["name"] for d in DICT["dimensions"] for f in d["features"]}


def main():
    rows = [json.loads(l) for l in open(ROOT / "data/eval/aspects.jsonl", encoding="utf-8")]
    total = reach = tp_reach = 0
    unreachable_by_name = {}
    for rec in rows:
        text = rec["text"]
        found = {a["feature_code"] for a in aspect_mod.extract(text)}
        for a in rec["aspects"]:
            c = a["feature_code"]
            total += 1
            if any(w and w in text for w in CODE2WORDS[c]):
                reach += 1
                if c in found:
                    tp_reach += 1
            else:
                unreachable_by_name[CODE2NAME[c]] = unreachable_by_name.get(CODE2NAME[c], 0) + 1
    print("金标方面总数 %d，其中原文有词面证据 %d（%.0f%%），无词面证据 %d（%.0f%%）"
          % (total, reach, 100 * reach / total, total - reach, 100 * (total - reach) / total))
    print("有证据的部分里，系统命中 %d → 可达召回 %.3f" % (tp_reach, tp_reach / reach))
    print("包含无证据部分的整体召回 %.3f（= %d / %d）" % (tp_reach / total, tp_reach, total))
    print("\n无词面证据最多的特性：")
    for k, v in sorted(unreachable_by_name.items(), key=lambda kv: -kv[1])[:10]:
        print("   %-10s %d" % (k, v))


if __name__ == "__main__":
    main()

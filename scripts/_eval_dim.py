# -*- coding: utf-8 -*-
"""按维度（6 个）而非特性（30 个）算 P/R，并给 dev/test 切片。

用法：python scripts/_eval_dim.py
理由：QI 只用维度分，特性码是内部实现细节；特性级 FP/FN 里有一类
      「系统认对了维度、认错了特性码」（如 贵→price 而标注写 overpriced），
      维度级不该被罚。
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "algo"))
from core import aspect as aspect_mod  # noqa: E402

DICT = json.loads((ROOT / "algo" / "data" / "aspect_dict.json").read_text(encoding="utf-8"))
CODE2DIM = {f["code"]: d["name"] for d in DICT["dimensions"] for f in d["features"]}


def main():
    rows = [json.loads(l) for l in open(ROOT / "data/eval/aspects.jsonl", encoding="utf-8")]

    def score(idx, level):
        tp = fp = fn = 0
        for i in idx:
            g = {CODE2DIM[a["feature_code"]] for a in rows[i]["aspects"]} if level == "dim" \
                else {a["feature_code"] for a in rows[i]["aspects"]}
            p = {CODE2DIM[a["feature_code"]] for a in aspect_mod.extract(rows[i]["text"])} if level == "dim" \
                else {a["feature_code"] for a in aspect_mod.extract(rows[i]["text"])}
            tp += len(g & p)
            fp += len(p - g)
            fn += len(g - p)
        P = tp / (tp + fp) if tp + fp else 0
        R = tp / (tp + fn) if tp + fn else 0
        F = 2 * P * R / (P + R) if P + R else 0
        return tp, fp, fn, P, R, F

    for level, label in (("feat", "特性级"), ("dim", "维度级")):
        print("=== %s ===" % label)
        for name, idx in (("全部", range(len(rows))),
                          ("dev(偶)", [i for i, r in enumerate(rows) if int(r["seq"]) % 2 == 0]),
                          ("test(奇)", [i for i, r in enumerate(rows) if int(r["seq"]) % 2 == 1])):
            tp, fp, fn, P, R, F = score(idx, level)
            print("  %-8s TP=%3d FP=%3d FN=%3d  P=%.3f R=%.3f F1=%.3f" % (name, tp, fp, fn, P, R, F))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""在 evaluate.py 结果之外做切片分析：标注人为空行、按标注人分组。

用法：python scripts/_eval_variant.py data/eval/aspects.jsonl
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "algo"))

from core import aspect as aspect_mod  # noqa: E402


def prf(gold, pred):
    tp = len(gold & pred)
    fp = len(pred - gold)
    fn = len(gold - pred)
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return tp, fp, fn, p, r, f


def main(path):
    rows = [json.loads(l) for l in open(path, encoding="utf-8")]
    gold, pred = [], []
    for rec in rows:
        g = {a["feature_code"] for a in rec["aspects"]}
        found = aspect_mod.extract(rec["text"])
        pd_ = {a["feature_code"] for a in found}
        gold.append(g)
        pred.append(pd_)

    def report(name, idx):
        g = [gold[i] for i in idx]
        p = [pred[i] for i in idx]
        tp = fp = fn = 0
        for a, b in zip(g, p):
            x, y, z, _, _, _ = prf(a, b)
            tp += x
            fp += y
            fn += z
        P = tp / (tp + fp) if tp + fp else 0
        R = tp / (tp + fn) if tp + fn else 0
        F = 2 * P * R / (P + R) if P + R else 0
        print("%-22s n=%3d TP=%3d FP=%3d FN=%3d  P=%.3f R=%.3f F1=%.3f" % (name, len(idx), tp, fp, fn, P, R, F))

    report("全部 300 行", range(len(rows)))
    nonempty = [i for i, g in enumerate(gold) if g]
    report("金标非空的行", nonempty)
    empty = [i for i, g in enumerate(gold) if not g]
    hit = sum(1 for i in empty if pred[i])
    print("金标留空的 %d 行中，系统仍判出方面的有 %d 行（占 %.0f%%，全部记 FP）"
          % (len(empty), hit, 100 * hit / len(empty) if empty else 0))
    print()
    # 按标注人分组（序号 1-175 甲、176-300 乙）
    a_idx = [i for i in range(len(rows)) if i < 175]
    b_idx = [i for i in range(len(rows)) if i >= 175]
    report("甲标注段 1-175", a_idx)
    report("乙标注段 176-300", b_idx)
    print()
    print("金标平均特性数：甲段 %.2f，乙段 %.2f"
          % (sum(len(gold[i]) for i in a_idx) / len(a_idx), sum(len(gold[i]) for i in b_idx) / len(b_idx)))
    print("系统平均命中数：  甲段 %.2f，乙段 %.2f"
          % (sum(len(pred[i]) for i in a_idx) / len(a_idx), sum(len(pred[i]) for i in b_idx) / len(b_idx)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "data/eval/aspects.jsonl"))

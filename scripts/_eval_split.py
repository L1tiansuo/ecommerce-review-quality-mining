# -*- coding: utf-8 -*-
"""按序号奇偶切 dev/test，分别报方面 P/R/F1。

用法：python scripts/_eval_split.py
dev = 偶数序号（调参用），test = 奇数序号（只报不改）。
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
    return tp, fp, fn


def main():
    rows = [json.loads(l) for l in open(ROOT / "data/eval/aspects.jsonl", encoding="utf-8")]
    gold, pred = [], []
    for rec in rows:
        gold.append({a["feature_code"] for a in rec["aspects"]})
        pred.append({a["feature_code"] for a in aspect_mod.extract(rec["text"])})

    def rep(name, idx):
        tp = fp = fn = 0
        for i in idx:
            x, y, z = prf(gold[i], pred[i])
            tp += x
            fp += y
            fn += z
        P = tp / (tp + fp) if tp + fp else 0
        R = tp / (tp + fn) if tp + fn else 0
        F = 2 * P * R / (P + R) if P + R else 0
        print("%-10s n=%3d  TP=%3d FP=%3d FN=%3d  P=%.3f R=%.3f F1=%.3f" % (name, len(idx), tp, fp, fn, P, R, F))
        return P, R, F

    dev = [i for i, r in enumerate(rows) if int(r["seq"]) % 2 == 0]
    test = [i for i, r in enumerate(rows) if int(r["seq"]) % 2 == 1]
    rep("dev(偶)", dev)
    rep("test(奇)", test)
    rep("全部", range(len(rows)))


if __name__ == "__main__":
    main()

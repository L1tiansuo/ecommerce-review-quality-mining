# -*- coding: utf-8 -*-
"""路线 A-1：用词表给语料打伪标签，训练方面分类器，在 300 条人工金标上评测。

用法：python scripts/train_aspect_pseudo.py [--n 20000]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "algo"))
from core import aspect as aspect_mod  # noqa: E402

DICT = json.loads((ROOT / "algo" / "data" / "aspect_dict.json").read_text(encoding="utf-8"))
CODES = [f["code"] for d in DICT["dimensions"] for f in d["features"]]
IDX = {c: i for i, c in enumerate(CODES)}
DIM = {f["code"]: d["name"] for d in DICT["dimensions"] for f in d["features"]}


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def score(pred, gold):
    tp = fp = fn = 0
    for p, g in zip(pred, gold):
        tp += len(p & g)
        fp += len(p - g)
        fn += len(g - p)
    return prf(tp, fp, fn) + (tp, fp, fn)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20000)
    a = ap.parse_args()

    df = pd.read_csv(ROOT / "data/seed/reviews.csv", dtype={"product_id": str})
    df = df[df["content_raw"].astype(str).str.len() >= 8]
    if len(df) > a.n:
        df = df.sample(n=a.n, random_state=0)
    texts = df["content_raw"].astype(str).tolist()
    print("伪标签语料 %d 条" % len(texts))

    Y = np.zeros((len(texts), len(CODES)), dtype=int)
    for i, t in enumerate(texts):
        for x in aspect_mod.extract(t):
            Y[i, IDX[x["feature_code"]]] = 1
    print("伪标签正例 %d（每条约 %.2f 个）" % (Y.sum(), Y.sum() / len(texts)))

    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 3), min_df=3, sublinear_tf=True, max_features=60000)
    X = vec.fit_transform(texts)

    gold_rows = [json.loads(l) for l in open(ROOT / "data/eval/aspects.jsonl", encoding="utf-8")]
    gtexts = [r["text"] for r in gold_rows]
    G = np.zeros((len(gtexts), len(CODES)), dtype=int)
    for i, r in enumerate(gold_rows):
        for x in r["aspects"]:
            G[i, IDX[x["feature_code"]]] = 1
    gold_sets = [{CODES[j] for j in range(len(CODES)) if G[i, j]} for i in range(len(G))]
    dict_sets = [{x["feature_code"] for x in aspect_mod.extract(t)} for t in gtexts]
    Xg = vec.transform(gtexts)

    clfs, mask = {}, []
    for j, c in enumerate(CODES):
        if Y[:, j].sum() < 20:
            continue
        clf = LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000, solver="liblinear")
        clf.fit(X, Y[:, j])
        clfs[c] = clf
        mask.append(j)
    print("可训练特性 %d 个" % len(clfs))

    proba = np.zeros((len(gtexts), len(CODES)))
    for j in mask:
        proba[:, j] = clfs[CODES[j]].predict_proba(Xg)[:, 1]

    print("\n=== 结果（300 条人工金标）===")
    P, R, F, *_ = score(dict_sets, gold_sets)
    print("  词表            P=%.3f R=%.3f F1=%.3f" % (P, R, F))
    best = None
    for th in (0.3, 0.4, 0.5, 0.6):
        ms = [{CODES[j] for j in mask if proba[i, j] >= th} for i in range(len(gtexts))]
        P, R, F, *_ = score(ms, gold_sets)
        print("  模型 th=%.1f      P=%.3f R=%.3f F1=%.3f" % (th, P, R, F))
        if best is None or F > best[1]:
            best = (th, F)
    th = best[0]
    ms = [{CODES[j] for j in mask if proba[i, j] >= th} for i in range(len(gtexts))]
    for name, sets in (("并集", [ms[i] | dict_sets[i] for i in range(len(gtexts))]),):
        P, R, F, tp, fp, fn = score(sets, gold_sets)
        print("  %s th=%.1f      P=%.3f R=%.3f F1=%.3f  (tp=%d fp=%d fn=%d)" % (name, th, P, R, F, tp, fp, fn))
        dP, dR, dF, *_ = score([{DIM[c] for c in s} for s in sets], [{DIM[c] for c in s} for s in gold_sets])
        print("  维度级并集      P=%.3f R=%.3f F1=%.3f" % (dP, dR, dF))


if __name__ == "__main__":
    main()

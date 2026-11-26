# -*- coding: utf-8 -*-
"""用大模型弱标注的数据训方面分类器，在 300 条人工金标上评测。

python scripts/train_aspect_llm.py
"""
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
    recs = [json.loads(l) for l in open(ROOT / "data/eval/llm_labels.jsonl", encoding="utf-8")]
    df = pd.read_csv(ROOT / "data/seed/reviews.csv", dtype={"product_id": str})
    df = df[df["content_raw"].astype(str).str.len().between(10, 160)]
    g0 = {json.loads(l)["text"] for l in open(ROOT / "data/eval/aspects.jsonl", encoding="utf-8")}
    df = df[~df["content_raw"].astype(str).isin(g0)]
    df = df.sample(n=min(3000, len(df)), random_state=7).reset_index(drop=True)
    df["rid"] = ["S%06d" % i for i in range(len(df))]
    tmap = dict(zip(df["rid"], df["content_raw"].astype(str)))
    texts, ids = [], []
    Y = np.zeros((len(recs), len(CODES)), dtype=int)
    keep = []
    for i, r in enumerate(recs):
        if r["review_id"] not in tmap:
            continue
        keep.append(i)
        texts.append(tmap[r["review_id"]])
        for a in r["aspects"]:
            if a["feature"] in IDX:
                Y[i, IDX[a["feature"]]] = 1
    Y = Y[keep]
    print("弱标注 %d 条，正例 %d（%.2f/条）" % (len(texts), Y.sum(), Y.sum() / max(len(texts), 1)))

    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 3), min_df=2, sublinear_tf=True, max_features=80000)
    X = vec.fit_transform(texts)

    rows = [json.loads(l) for l in open(ROOT / "data/eval/aspects.jsonl", encoding="utf-8")]
    gtexts = [r["text"] for r in rows]
    G = np.zeros((len(gtexts), len(CODES)), dtype=int)
    for i, r in enumerate(rows):
        for x in r["aspects"]:
            G[i, IDX[x["feature_code"]]] = 1
    gold_sets = [{CODES[j] for j in range(len(CODES)) if G[i, j]} for i in range(len(G))]
    dict_sets = [{x["feature_code"] for x in aspect_mod.extract(t)} for t in gtexts]
    Xg = vec.transform(gtexts)

    clfs, mask = {}, []
    for j, c in enumerate(CODES):
        if Y[:, j].sum() < 10:
            continue
        clf = LogisticRegression(C=1.0, class_weight="balanced", max_iter=2000, solver="liblinear")
        clf.fit(X, Y[:, j])
        clfs[c] = clf
        mask.append(j)
    print("可训练特性 %d" % len(clfs))

    proba = np.zeros((len(gtexts), len(CODES)))
    for j in mask:
        proba[:, j] = clfs[CODES[j]].predict_proba(Xg)[:, 1]

    P, R, F, *_ = score(dict_sets, gold_sets)
    print("词表      P=%.3f R=%.3f F1=%.3f" % (P, R, F))
    best = None
    for th in (0.2, 0.3, 0.4, 0.5, 0.6):
        ms = [{CODES[j] for j in mask if proba[i, j] >= th} for i in range(len(gtexts))]
        P, R, F, tp, fp, fn = score(ms, gold_sets)
        print("模型 th=%.1f P=%.3f R=%.3f F1=%.3f (tp=%d fp=%d fn=%d)" % (th, P, R, F, tp, fp, fn))
        if best is None or F > best[1]:
            best = (th, F)
    th = best[0]
    ms = [{CODES[j] for j in mask if proba[i, j] >= th} for i in range(len(gtexts))]
    union = [ms[i] | dict_sets[i] for i in range(len(gtexts))]
    P, R, F, tp, fp, fn = score(union, gold_sets)
    print("并集 th=%.1f P=%.3f R=%.3f F1=%.3f (tp=%d fp=%d fn=%d)" % (th, P, R, F, tp, fp, fn))
    dP, dR, dF, *_ = score([{DIM[c] for c in s} for s in union], [{DIM[c] for c in s} for s in gold_sets])
    print("维度级并集 P=%.3f R=%.3f F1=%.3f" % (dP, dR, dF))


if __name__ == "__main__":
    main()

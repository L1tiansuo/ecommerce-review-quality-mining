# -*- coding: utf-8 -*-
"""方面识别的弱监督分类器（路线 A）。

训练数据：data/eval/aspects.jsonl 的 300 条人工金标（5 折交叉验证，OOF 预测）。
对照：词表法（core.aspect.extract）。
输出：词表 / 模型 / 并集 三种口径的 P/R/F1，以及调阈值后的数字。

用法：python scripts/train_aspect.py [--save]
"""
import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold
from sklearn.pipeline import FeatureUnion

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "algo"))
from core import aspect as aspect_mod  # noqa: E402

DICT = json.loads((ROOT / "algo" / "data" / "aspect_dict.json").read_text(encoding="utf-8"))
CODES = [f["code"] for d in DICT["dimensions"] for f in d["features"]]
IDX = {c: i for i, c in enumerate(CODES)}


def load_gold():
    rows = [json.loads(l) for l in open(ROOT / "data/eval/aspects.jsonl", encoding="utf-8")]
    texts = [r["text"] for r in rows]
    Y = np.zeros((len(rows), len(CODES)), dtype=int)
    for i, r in enumerate(rows):
        for a in r["aspects"]:
            Y[i, IDX[a["feature_code"]]] = 1
    return rows, texts, Y


def make_pipe():
    return FeatureUnion([
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 3), min_df=1, sublinear_tf=True)),
        ("word", TfidfVectorizer(analyzer="word", token_pattern=r"(?u)\b\w+\b", ngram_range=(1, 2), min_df=1, sublinear_tf=True)),
    ])


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def score(pred_sets, gold_sets):
    tp = fp = fn = 0
    for p, g in zip(pred_sets, gold_sets):
        tp += len(p & g)
        fp += len(p - g)
        fn += len(g - p)
    return prf(tp, fp, fn) + (tp, fp, fn)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()

    rows, texts, Y = load_gold()
    gold_sets = [{CODES[j] for j in range(len(CODES)) if Y[i, j]} for i in range(len(Y))]
    dict_sets = [{x["feature_code"] for x in aspect_mod.extract(t)} for t in texts]

    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    oof = np.zeros_like(Y, dtype=float)
    for tr, te in kf.split(texts):
        pipe = make_pipe()
        Xtr = pipe.fit_transform([texts[i] for i in tr])
        Xte = pipe.transform([texts[i] for i in te])
        for j in range(len(CODES)):
            ytr = Y[tr, j]
            if ytr.sum() < 2:
                continue
            clf = LogisticRegression(C=2.0, class_weight="balanced", max_iter=2000, solver="liblinear")
            clf.fit(Xtr, ytr)
            oof[te, j] = clf.predict_proba(Xte)[:, 1]

    print("=== 三种口径（300 条金标，模型为 5 折 OOF）===")
    for name, sets in (("词表", dict_sets),):
        P, R, F, tp, fp, fn = score(sets, gold_sets)
        print("  %-10s P=%.3f R=%.3f F1=%.3f  (tp=%d fp=%d fn=%d)" % (name, P, R, F, tp, fp, fn))

    best = None
    for th in (0.3, 0.4, 0.5, 0.6):
        ms = [{CODES[j] for j in range(len(CODES)) if oof[i, j] >= th} for i in range(len(Y))]
        P, R, F, tp, fp, fn = score(ms, gold_sets)
        print("  模型 th=%.1f  P=%.3f R=%.3f F1=%.3f  (tp=%d fp=%d fn=%d)" % (th, P, R, F, tp, fp, fn))
        if best is None or F > best[1]:
            best = (th, F)

    th = best[0]
    ms = [{CODES[j] for j in range(len(CODES)) if oof[i, j] >= th} for i in range(len(Y))]
    union = [ms[i] | dict_sets[i] for i in range(len(Y))]
    P, R, F, tp, fp, fn = score(union, gold_sets)
    print("  并集 th=%.1f  P=%.3f R=%.3f F1=%.3f  (tp=%d fp=%d fn=%d)" % (th, P, R, F, tp, fp, fn))

    # 维度级
    DIM = {f["code"]: d["name"] for d in DICT["dimensions"] for f in d["features"]}

    def dims(sets):
        return [{DIM[c] for c in s} for s in sets]

    for name, sets in (("词表", dict_sets), ("模型 th=%.1f" % th, ms), ("并集", union)):
        P, R, F, tp, fp, fn = score(dims(sets), dims(gold_sets))
        print("  维度级 %-10s P=%.3f R=%.3f F1=%.3f" % (name, P, R, F))

    if a.save:
        pipe = make_pipe()
        X = pipe.fit_transform(texts)
        clfs = {}
        for j, c in enumerate(CODES):
            if Y[:, j].sum() < 2:
                continue
            clf = LogisticRegression(C=2.0, class_weight="balanced", max_iter=2000, solver="liblinear")
            clf.fit(X, Y[:, j])
            clfs[c] = clf
        out = ROOT / "algo" / "models" / "aspect_clf.joblib"
        out.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"vectorizer": pipe, "clfs": clfs, "threshold": th}, out)
        print("已保存模型 →", out)


if __name__ == "__main__":
    main()

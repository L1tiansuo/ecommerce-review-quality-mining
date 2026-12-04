# -*- coding: utf-8 -*-
"""用当前模型复算 test_1000 的混淆矩阵，判定 metrics.json 与 PPT 哪个对。"""
import json
import sys
from pathlib import Path

ROOT = Path(r"D:\Learning\Program\quality-review")
sys.path.insert(0, str(ROOT / "algo"))

import joblib  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.metrics import classification_report, confusion_matrix, f1_score  # noqa: E402

model = joblib.load(ROOT / "algo/models/sentiment.joblib")
df = pd.read_csv(ROOT / "data/eval/test_1000.csv")
gold = df["label"].tolist()
pred = ["pos" if p == 1 else "neg" for p in model.predict(df["text"].tolist())]

cm = confusion_matrix(gold, pred, labels=["neg", "pos"])
report = classification_report(gold, pred, labels=["neg", "pos"], output_dict=True)
print("n =", len(gold))
print("confusion (rows=gold neg,pos ; cols=pred neg,pos):")
print(cm)
tn, fp, fn, tp = cm.ravel()
print("tn=%d fp=%d fn=%d tp=%d" % (tn, fp, fn, tp))
print("macro_f1 = %.6f  acc = %.6f" % (f1_score(gold, pred, average="macro"), (tp + tn) / len(gold)))
m = json.load(open(ROOT / "docs/metrics.json", encoding="utf-8"))
print("metrics.json binary:", json.dumps(m["sentiment"].get("binary", {}), ensure_ascii=False)[:400])
print("metrics.json macro_f1:", m["sentiment"].get("macro_f1"))
t = json.load(open(ROOT / "docs/training_metrics.json", encoding="utf-8"))
print("training_metrics n_test:", t.get("n_test"), "acc:", t["binary"]["accuracy"])

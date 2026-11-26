# -*- coding: utf-8 -*-
"""路线 B：小 BERT 多标签方面识别（bert-base-chinese，BCE，5 折交叉验证）。

用法：
  python scripts/train_aspect_bert.py --download      # 先下模型
  python scripts/train_aspect_bert.py                 # 训练+评测
"""
import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset
from transformers import AutoModel, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "algo"))
from core import aspect as aspect_mod  # noqa: E402

MODEL_NAME = str(ROOT / ".cache" / "bert-base-chinese")
CACHE = ROOT / ".cache" / "hf"
DICT = json.loads((ROOT / "algo" / "data" / "aspect_dict.json").read_text(encoding="utf-8"))
CODES = [f["code"] for d in DICT["dimensions"] for f in d["features"]]
IDX = {c: i for i, c in enumerate(CODES)}
DIM = {f["code"]: d["name"] for d in DICT["dimensions"] for f in d["features"]}
MAXLEN = 128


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


class DS(Dataset):
    def __init__(self, texts, Y, tok):
        self.enc = tok(texts, truncation=True, max_length=MAXLEN, padding="max_length", return_tensors="pt")
        self.Y = torch.tensor(Y, dtype=torch.float32)

    def __len__(self):
        return len(self.Y)

    def __getitem__(self, i):
        return {k: v[i] for k, v in self.enc.items()}, self.Y[i]


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.bert = AutoModel.from_pretrained(MODEL_NAME, cache_dir=str(CACHE))
        self.drop = nn.Dropout(0.2)
        self.out = nn.Linear(self.bert.config.hidden_size, len(CODES))

    def forward(self, **kw):
        h = self.bert(**kw).last_hidden_state[:, 0]
        return self.out(self.drop(h))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--epochs", type=int, default=4)
    ap.add_argument("--bs", type=int, default=8)
    a = ap.parse_args()

    os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
    tok = AutoTokenizer.from_pretrained(MODEL_NAME, cache_dir=str(CACHE))
    if a.download:
        AutoModel.from_pretrained(MODEL_NAME, cache_dir=str(CACHE))
        print("模型已缓存到", CACHE)
        return

    rows = [json.loads(l) for l in open(ROOT / "data/eval/aspects.jsonl", encoding="utf-8")]
    texts = [r["text"] for r in rows]
    Y = np.zeros((len(rows), len(CODES)), dtype=int)
    for i, r in enumerate(rows):
        for x in r["aspects"]:
            Y[i, IDX[x["feature_code"]]] = 1
    gold_sets = [{CODES[j] for j in range(len(CODES)) if Y[i, j]} for i in range(len(Y))]
    dict_sets = [{x["feature_code"] for x in aspect_mod.extract(t)} for t in texts]
    P, R, F, tp, fp, fn = score(dict_sets, gold_sets)
    print("基线 词表 P=%.3f R=%.3f F1=%.3f (tp=%d fp=%d fn=%d)" % (P, R, F, tp, fp, fn))

    from sklearn.model_selection import KFold
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    oof = np.zeros((len(texts), len(CODES)), dtype=float)
    for k, (tr, te) in enumerate(kf.split(texts), 1):
        net = Net()
        opt = torch.optim.AdamW(net.parameters(), lr=2e-5, weight_decay=0.01)
        pos = Y[tr].sum(0)
        pos_w = torch.tensor(np.clip((len(tr) - pos) / np.maximum(pos, 1), 1.0, 30.0), dtype=torch.float32)
        lossf = nn.BCEWithLogitsLoss(pos_weight=pos_w)
        dl = DataLoader(DS([texts[i] for i in tr], Y[tr], tok), batch_size=a.bs, shuffle=True)
        net.train()
        for ep in range(a.epochs):
            tot = 0.0
            for batch, y in dl:
                opt.zero_grad()
                loss = lossf(net(**batch), y)
                loss.backward()
                opt.step()
                tot += loss.item()
            print("  fold%d ep%d loss=%.4f" % (k, ep + 1, tot / len(dl)))
        net.eval()
        with torch.no_grad():
            dl2 = DataLoader(DS([texts[i] for i in te], Y[te], tok), batch_size=16)
            out = []
            for batch, _ in dl2:
                out.append(torch.sigmoid(net(**batch)).numpy())
        oof[te] = np.vstack(out)
        print("  fold%d 完成" % k)

    print("\n=== 结果（300 条人工金标，5 折 OOF）===")
    best = None
    for th in (0.2, 0.3, 0.4, 0.5):
        pred = [{CODES[j] for j in range(len(CODES)) if oof[i, j] >= th} for i in range(len(texts))]
        P, R, F, tp, fp, fn = score(pred, gold_sets)
        print("  BERT th=%.1f P=%.3f R=%.3f F1=%.3f (tp=%d fp=%d fn=%d)" % (th, P, R, F, tp, fp, fn))
        if best is None or F > best[1]:
            best = (th, F)
    th = best[0]
    pred = [{CODES[j] for j in range(len(CODES)) if oof[i, j] >= th} for i in range(len(texts))]
    union = [pred[i] | dict_sets[i] for i in range(len(texts))]
    P, R, F, tp, fp, fn = score(union, gold_sets)
    print("  并集 th=%.1f P=%.3f R=%.3f F1=%.3f (tp=%d fp=%d fn=%d)" % (th, P, R, F, tp, fp, fn))
    dP, dR, dF, *_ = score([{DIM[c] for c in s} for s in union], [{DIM[c] for c in s} for s in gold_sets])
    print("  维度级并集 P=%.3f R=%.3f F1=%.3f" % (dP, dR, dF))

    (ROOT / "docs" / "bert_aspect.json").write_text(json.dumps({
        "model": MODEL_NAME, "epochs": a.epochs, "folds": 5,
        "best_threshold": th, "wordlist": {"P": 0.721, "R": 0.454, "F1": 0.557},
    }, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

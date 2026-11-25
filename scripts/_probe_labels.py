# -*- coding: utf-8 -*-
"""临时：盘点人工标注的填写情况。"""
import re
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "data" / "eval"


def show(title, path, reader):
    df = reader(path)
    print("=" * 70)
    print(title, path.name, "shape=", df.shape)
    print("columns:", list(df.columns)[:12])
    for col in ("序号", "原文", "标注", "标注人", "双标"):
        if col in df.columns:
            s = df[col].fillna("").astype(str).str.strip()
            filled = int((s != "").sum())
            print(f"  {col}: 非空 {filled}/{len(df)}")
    if "标注" in df.columns:
        s = df["标注"].fillna("").astype(str).str.strip()
        rows = df[s != ""]
        nums = pd.to_numeric(rows["序号"], errors="coerce").dropna().astype(int)
        print("  已填序号范围:", nums.min() if len(nums) else "-", "~", nums.max() if len(nums) else "-")
        toks = Counter()
        for cell in s[s != ""]:
            for part in re.split(r"[;；,，\n]+", cell):
                part = part.strip()
                if not part:
                    continue
                name = re.split(r"[:：]", part)[0].strip()
                if name:
                    toks[name] += 1
        print("  特性写法 Top20:", toks.most_common(20))
        print("  唯一写法数:", len(toks))
        print("  样例:", s[s != ""].head(5).tolist())


show("A 组", EVAL / "标注1-175.csv", lambda p: pd.read_csv(p, encoding="gbk", dtype=str))
show("B 组", EVAL / "标注176-300条(1).xlsx", lambda p: pd.read_excel(p, dtype=str))

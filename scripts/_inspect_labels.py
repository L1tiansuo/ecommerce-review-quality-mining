# -*- coding: utf-8 -*-
"""盘点人工标注：CSV(1-175) + XLSX(176-300) 的填写情况与命名问题。"""
import re
import collections
import pandas as pd

CSV = "data/eval/标注1-175.csv"
XLSX = "data/eval/标注176-300条(1).xlsx"


def load_csv():
    df = pd.read_csv(CSV, encoding="gbk", dtype=str)
    cols = ["序号", "review_id", "product_id", "双标", "原文", "标注", "备注"]
    df = df[cols].copy()
    return df


def load_xlsx():
    df = pd.read_excel(XLSX, dtype=str)
    return df


def summarize(df, tag):
    df = df.copy()
    df["标注"] = df["标注"].fillna("").astype(str).str.strip()
    filled = df[df["标注"] != ""]
    print("=" * 20, tag)
    print("列:", list(df.columns))
    print("行数:", len(df), "已填:", len(filled))
    if len(filled):
        nums = pd.to_numeric(filled["序号"], errors="coerce").dropna().astype(int)
        print("已填序号范围:", nums.min(), "-", nums.max())
    return filled


def features(filled):
    c = collections.Counter()
    bad = []
    for _, r in filled.iterrows():
        raw = r["标注"]
        for part in re.split(r"[;；,，\n]", raw):
            part = part.strip()
            if not part:
                continue
            if ":" not in part and "：" not in part:
                bad.append((r["序号"], raw, part))
                continue
            name, pol = re.split(r"[:：]", part, maxsplit=1)
            c[name.strip()] += 1
            if pol.strip() not in {"正", "负", "中", "+", "-", "0", "1", "-1", "中性"}:
                bad.append((r["序号"], raw, part))
    print("出现的特性名:", c.most_common())
    if bad:
        print("疑似格式问题:", len(bad))
        for b in bad[:12]:
            print("   序号", b[0], "|", b[1], "| 片段:", b[2])


if __name__ == "__main__":
    a = summarize(load_csv(), "CSV 标注1-175")
    features(a)
    try:
        b = summarize(load_xlsx(), "XLSX 176-300")
        features(b)
    except Exception as e:  # noqa
        print("读 xlsx 失败:", e)

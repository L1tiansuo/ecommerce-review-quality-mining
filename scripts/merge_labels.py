# -*- coding: utf-8 -*-
"""合并两份人工标注，算一致性，产出 import_labels.py 能读的 UTF-8 表。

用法：
    python scripts/merge_labels.py

输入：data/eval/标注1-175.csv（甲，GBK）与 data/eval/标注176-300条(1).xlsx（乙）
输出：data/eval/aspects_label_merged.csv（UTF-8 BOM）
合并规则：序号 1—175 用甲，176—300 用乙；1—50 双标区两者都有，取甲并在报告里给出不一致数。
"""
import json
import re
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "data" / "eval"
DICT = json.loads((ROOT / "algo" / "data" / "aspect_dict.json").read_text(encoding="utf-8"))

NAME2CODE, SYN2CODE, CODES = {}, {}, []
for dim in DICT["dimensions"]:
    for ft in dim["features"]:
        NAME2CODE[ft["name"]] = ft["code"]
        CODES.append(ft["code"])
        for syn in ft["synonyms"]:
            SYN2CODE[syn] = ft["code"]

POL = {"正": 1, "+": 1, "1": 1, "负": -1, "-": -1, "-1": -1, "中": 0, "0": 0}
SPLIT = re.compile(r"[;；,，\n]+")
SUFFIX = ("方面", "问题", "质量", "服务", "情况")


def resolve(token):
    token = token.strip()
    if not token:
        return None
    if token in NAME2CODE:
        return NAME2CODE[token]
    if token in CODES:
        return token
    if token in SYN2CODE:
        return SYN2CODE[token]
    for suf in SUFFIX:
        t = token.replace(suf, "")
        if t in NAME2CODE:
            return NAME2CODE[t]
        if t in SYN2CODE:
            return SYN2CODE[t]
    return None


def parse(cell):
    """'内容:正;配送时效:负' -> [('内容','content',1), ...]，认不出的 code 为 None。"""
    out = []
    for part in SPLIT.split(str(cell or "")):
        part = part.strip()
        if not part:
            continue
        if ":" in part or "：" in part:
            name, pol = re.split(r"[:：]", part, maxsplit=1)
        else:
            name, pol = part, ""
        name, pol = name.strip(), pol.strip()
        code = resolve(name)
        out.append((name, code, POL.get(pol)))
    return out


def load(path, encoding=None):
    df = pd.read_csv(path, encoding=encoding, dtype=str) if encoding else pd.read_excel(path, dtype=str)
    df["序号"] = pd.to_numeric(df["序号"], errors="coerce").astype("Int64")
    df = df[df["序号"].notna()].copy()
    df["序号"] = df["序号"].astype(int)
    df["原文"] = df["原文"].fillna("").astype(str).str.strip()
    if "标注" not in df.columns:
        df["标注"] = df["新标注"] if "新标注" in df.columns else ""
    df["标注"] = df["标注"].fillna("").astype(str).str.strip()
    return df.set_index("序号")


def feat_set(cell):
    """只取能认出且极性别非空的特性，返回 {code: polarity}。"""
    got = {}
    for name, code, pol in parse(cell):
        if code and pol is not None and code not in got:
            got[code] = pol
    return got


def kappa(rows_a, rows_b):
    """行×特性 的出现与否做二分类一致性（Cohen's kappa）。"""
    cells = [(i, c) for i in rows_a.index for c in CODES]
    pa = [1 if c in rows_a[i] else 0 for i, c in cells]
    pb = [1 if c in rows_b[i] else 0 for i, c in cells]
    n = len(cells)
    agree = sum(1 for x, y in zip(pa, pb) if x == y)
    po = agree / n
    ea = sum(pa) / n
    eb = sum(pb) / n
    pe = ea * eb + (1 - ea) * (1 - eb)
    k = (po - pe) / (1 - pe) if pe != 1 else 0.0
    return po, pe, k, n


def main():
    # 甲已按 v2 规范重标（新标注列）；若该文件不存在则退回旧表
    new_a = EVAL / "甲重标1-175.csv"
    if new_a.exists():
        a = load(new_a, encoding="utf-8-sig")
        a["标注"] = a["新标注"].fillna("").astype(str).str.strip()
        who_a = "甲(v2 重标)"
    else:
        a = load(EVAL / "标注1-175.csv", encoding="gbk")
        who_a = "甲(v1)"
    b = load(EVAL / "标注176-300条(1).xlsx")
    print("甲的数据源：%s" % who_a)

    common = a.index.intersection(b.index)
    diff_text = [(i, a.at[i, "原文"], b.at[i, "原文"]) for i in common if a.at[i, "原文"] != b.at[i, "原文"]]
    print("原文一致：%d/%d 行一致" % (len(common) - len(diff_text), len(common)))
    for i, ta, tb in diff_text[:5]:
        print("  行 %s 不一致：A=%s | B=%s" % (i, ta[:30], tb[:30]))

    ba = {i: feat_set(a.at[i, "标注"]) for i in common if a.at[i, "标注"]}
    bb = {i: feat_set(b.at[i, "标注"]) for i in common if b.at[i, "标注"]}
    both = sorted(set(ba) & set(bb))
    if both:
        sa = pd.Series({i: ba[i] for i in both})
        sb = pd.Series({i: bb[i] for i in both})
        po, pe, k, n = kappa(sa, sb)
        print("重叠行 %d 行 → 一致性 Po=%.3f Pe=%.3f kappa=%.3f（%d 个判定格）" % (len(both), po, pe, k, n))
        # 极性一致率
        pol_same = pol_tot = 0
        for i in both:
            for c in set(ba[i]) & set(bb[i]):
                pol_tot += 1
                pol_same += ba[i][c] == bb[i][c]
        if pol_tot:
            print("  两者都提到的特性中，极性一致 %d/%d = %.1f%%" % (pol_same, pol_tot, 100 * pol_same / pol_tot))
        # 每条的特性数差异
        gap = [(i, len(ba[i]), len(bb[i])) for i in both]
        print("  每条特性数：甲平均 %.2f，乙平均 %.2f" % (sum(x[1] for x in gap) / len(gap), sum(x[2] for x in gap) / len(gap)))
    else:
        print("没有重叠标注行，无法算 kappa")

    unknown = Counter()
    rows = []
    for i in range(1, 301):
        src, who = (a, "甲") if i <= 175 else (b, "乙")
        if i not in src.index:
            continue
        cell = src.at[i, "标注"]
        text = src.at[i, "原文"]
        parts, seen = [], set()
        for name, code, pol in parse(cell):
            if code is None:
                unknown[name] += 1
                continue
            if pol is None:
                unknown[name + "(极性缺失)"] += 1
                continue
            if code in seen:
                continue
            seen.add(code)
            parts.append("%s:%s" % (code, {1: "正", -1: "负", 0: "中"}[pol]))
        rows.append({"序号": i, "原文": text, "标注": ";".join(parts), "标注人": who})

    out = pd.DataFrame(rows)[["序号", "原文", "标注", "标注人"]]
    out.to_csv(EVAL / "aspects_label_merged.csv", index=False, encoding="utf-8-sig")
    filled = int((out["标注"] != "").sum())
    total = sum(len(x.split(";")) for x in out["标注"] if x)
    print("\n写出 aspects_label_merged.csv：%d 行，其中有方面 %d 行、留空 %d 行，共 %d 个方面"
          % (len(out), filled, len(out) - filled, total))
    print("甲覆盖 %d 行，乙覆盖 %d 行" % ((out["标注人"] == "甲").sum(), (out["标注人"] == "乙").sum()))
    if unknown:
        print("认不出的写法：", unknown.most_common(10))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""标注质量审计：一致性问题、空白行争议、词面缺失、极性异常。

用法：python scripts/_label_audit.py
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "data" / "eval"
DICT = json.loads((ROOT / "algo" / "data" / "aspect_dict.json").read_text(encoding="utf-8"))

CODE2FEAT = {f["code"]: f for d in DICT["dimensions"] for f in d["features"]}
NAME2CODE = {f["name"]: f["code"] for d in DICT["dimensions"] for f in d["features"]}
SYN2CODE = {s: f["code"] for d in DICT["dimensions"] for f in d["features"] for s in f["synonyms"]}
CODE2NAME = {c: f["name"] for c, f in CODE2FEAT.items()}

POL = {"正": 1, "+": 1, "1": 1, "负": -1, "-": -1, "-1": -1, "中": 0, "0": 0}
SPLIT = re.compile(r"[;；,，\n]+")


def resolve(t):
    t = t.strip()
    if t in NAME2CODE:
        return NAME2CODE[t]
    if t in CODE2FEAT:
        return t
    if t in SYN2CODE:
        return SYN2CODE[t]
    for suf in ("方面", "问题", "质量", "服务", "情况"):
        if t.replace(suf, "") in NAME2CODE:
            return NAME2CODE[t.replace(suf, "")]
        if t.replace(suf, "") in SYN2CODE:
            return SYN2CODE[t.replace(suf, "")]
    return None


def parse(cell):
    got = {}
    for part in SPLIT.split(str(cell or "")):
        part = part.strip()
        if not part:
            continue
        if ":" in part or "：" in part:
            name, pol = re.split(r"[:：]", part, maxsplit=1)
        else:
            name, pol = part, ""
        code = resolve(name.strip())
        if code and pol.strip() in POL:
            got.setdefault(code, POL[pol.strip()])
    return got


def load(path, enc=None):
    df = pd.read_csv(path, encoding=enc, dtype=str) if enc else pd.read_excel(path, dtype=str)
    df["序号"] = pd.to_numeric(df["序号"], errors="coerce")
    df = df[df["序号"].notna()].copy()
    df["序号"] = df["序号"].astype(int)
    for c in ("原文", "标注", "双标"):
        if c in df.columns:
            df[c] = df[c].fillna("").astype(str).str.strip()
    return df.set_index("序号")


def main():
    a = load(EVAL / "标注1-175.csv", "gbk")
    b = load(EVAL / "标注176-300条(1).xlsx")
    a["feats"] = [parse(x) for x in a["标注"]]
    b["feats"] = [parse(x) for x in b["标注"]]

    print("【1】填写率")
    print("  甲 1-175：已填 %d / 175 = %.0f%%" % ((a.loc[1:175, "标注"] != "").sum(), 100 * (a.loc[1:175, "标注"] != "").sum() / 175))
    print("  乙 1-50 + 176-300：已填 %d / 175 = %.0f%%"
          % (((b.loc[1:50, "标注"] != "").sum() + (b.loc[176:300, "标注"] != "").sum()),
             100 * ((b.loc[1:50, "标注"] != "").sum() + (b.loc[176:300, "标注"] != "").sum()) / 175))
    print("  甲平均特性数 %.2f，乙平均特性数 %.2f" % (a["feats"].apply(len).mean(), b["feats"].apply(len).mean()))

    print("\n【2】双标区（1-50）逐行对照：")
    same = diff = 0
    for i in range(1, 51):
        fa, fb = a.at[i, "feats"], b.at[i, "feats"]
        if fa == fb:
            same += 1
            continue
        diff += 1
        only_a = {CODE2NAME[c] for c in set(fa) - set(fb)}
        only_b = {CODE2NAME[c] for c in set(fb) - set(fa)}
        pol = {CODE2NAME[c] for c in set(fa) & set(fb) if fa[c] != fb[c]}
        bits = []
        if only_a:
            bits.append("仅甲:" + "/".join(sorted(only_a)))
        if only_b:
            bits.append("仅乙:" + "/".join(sorted(only_b)))
        if pol:
            bits.append("极性不同:" + "/".join(sorted(pol)))
        print("   行 %2d %s" % (i, "；".join(bits)))
        print("        %s" % a.at[i, "原文"][:60].replace("\n", " "))
    print("  完全相同 %d 行，有差异 %d 行" % (same, diff))

    print("\n【3】标注了但原文里找不到对应词面（可能标错行或凭印象标）")
    bad = 0
    for who, df, rng in (("甲", a, range(1, 176)), ("乙", b, list(range(1, 51)) + list(range(176, 301)))):
        for i in rng:
            if i not in df.index:
                continue
            text = df.at[i, "原文"]
            for code in df.at[i, "feats"]:
                words = CODE2FEAT[code]["synonyms"] + [CODE2FEAT[code]["name"]]
                if not any(w and w in text for w in words):
                    bad += 1
                    print("   %s 行 %s [%s] 原文：%s" % (who, i, CODE2NAME[code], text[:50].replace("\n", " ")))
    print("  合计 %d 处" % bad)

    print("\n【4】极性与原文情感词明显相反（粗筛）")
    NEGW = ("差", "烂", "坏", "失望", "垃圾", "退货", "不行", "难用", "后悔", "假", "错")
    POSW = ("好", "棒", "满意", "喜欢", "不错", "推荐", "赞", "优秀")
    flag = 0
    for who, df, rng in (("甲", a, range(1, 176)), ("乙", b, list(range(1, 51)) + list(range(176, 301)))):
        for i in rng:
            if i not in df.index:
                continue
            text = df.at[i, "原文"]
            for code, pol in df.at[i, "feats"].items():
                if pol > 0 and any(w in text for w in NEGW) and not any(w in text for w in POSW):
                    flag += 1
                    if flag <= 8:
                        print("   %s 行 %s [%s:正] %s" % (who, i, CODE2NAME[code], text[:50].replace("\n", " ")))
    print("  疑似 %d 处（粗筛，需人工确认）" % flag)


if __name__ == "__main__":
    main()

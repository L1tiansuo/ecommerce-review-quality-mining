# -*- coding: utf-8 -*-
"""生成两张复核表：双标区语义分歧行、甲段空白行。

用法：python scripts/make_adjudication.py
输出：data/eval/仲裁表_双标分歧.csv、data/eval/复核表_甲段空白.csv
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "data" / "eval"
DICT = json.loads((ROOT / "algo" / "data" / "aspect_dict.json").read_text(encoding="utf-8"))

NAME2CODE = {f["name"]: f["code"] for d in DICT["dimensions"] for f in d["features"]}
SYN2CODE = {s: f["code"] for d in DICT["dimensions"] for f in d["features"] for s in f["synonyms"]}
CODE2FEAT = {f["code"]: f for d in DICT["dimensions"] for f in d["features"]}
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


def canon(cell):
    """→ {code: polarity}"""
    s = re.sub(r"([正负中])(?=[\u4e00-\u9fa5])", r"\1;", cell or "")
    got = {}
    for part in SPLIT.split(s):
        part = part.strip()
        if not part:
            continue
        if ":" in part or "：" in part:
            name, pol = re.split(r"[:：]", part, maxsplit=1)
        else:
            name, pol = part, ""
        code = resolve(name)
        if code and pol.strip() in POL:
            got.setdefault(code, POL[pol.strip()])
    return got


def human(d):
    sym = {1: "正", -1: "负", 0: "中"}
    return ";".join("%s:%s" % (CODE2NAME[c], sym[p]) for c, p in sorted(d.items()))


def load(path, enc=None):
    df = pd.read_csv(path, encoding=enc, dtype=str) if enc else pd.read_excel(path, dtype=str)
    df["序号"] = pd.to_numeric(df["序号"], errors="coerce")
    df = df[df["序号"].notna()].copy()
    df["序号"] = df["序号"].astype(int)
    df["标注"] = df["标注"].fillna("").astype(str).str.strip()
    df["原文"] = df["原文"].fillna("").astype(str).str.strip()
    return df.set_index("序号")


def main():
    a = load(EVAL / "标注1-175.csv", "gbk")
    b = load(EVAL / "标注176-300条(1).xlsx")

    rows, same = [], 0
    for i in range(1, 51):
        ca, cb = canon(a.at[i, "标注"]), canon(b.at[i, "标注"])
        if ca == cb:
            same += 1
            continue
        only_a = {CODE2NAME[c] for c in set(ca) - set(cb)}
        only_b = {CODE2NAME[c] for c in set(cb) - set(ca)}
        pol = {CODE2NAME[c] for c in set(ca) & set(cb) if ca[c] != cb[c]}
        rows.append({
            "序号": i,
            "原文": a.at[i, "原文"],
            "甲": human(ca),
            "乙": human(cb),
            "仅甲有": "/".join(sorted(only_a)),
            "仅乙有": "/".join(sorted(only_b)),
            "极性不一致": "/".join(sorted(pol)),
            "最终标注": "",
        })
    pd.DataFrame(rows).to_csv(EVAL / "仲裁表_双标分歧.csv", index=False, encoding="utf-8-sig")
    print("双标 50 行：完全一致 %d 行，需仲裁 %d 行 → 仲裁表_双标分歧.csv" % (same, len(rows)))

    blank = [i for i in range(51, 176) if i in a.index and a.at[i, "标注"] == ""]
    rows2 = [{"序号": i, "原文": a.at[i, "原文"], "标注": "", "备注": ""} for i in blank]
    pd.DataFrame(rows2).to_csv(EVAL / "复核表_甲段空白.csv", index=False, encoding="utf-8-sig")
    print("51—175 段甲留空 %d 行 → 复核表_甲段空白.csv" % len(rows2))


if __name__ == "__main__":
    main()

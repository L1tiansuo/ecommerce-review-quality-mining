# -*- coding: utf-8 -*-
"""生成甲的校准材料与重标表，以及乙的独立盲标表。

用法：python scripts/make_calibration.py

输出：
  data/eval/标注规范v2.md          —— 规则 + 10 个示例（示例全部取自 176—300 段，甲没标过，不泄露答案）
  data/eval/甲重标_1-175.csv       —— 甲重标用，带他原来的标注
  data/eval/乙盲标_40行.csv        —— 乙盲标用（从 51—175 抽 40 行，乙从未见过）
"""
import json
import random
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "data" / "eval"
DICT = json.loads((ROOT / "algo" / "data" / "aspect_dict.json").read_text(encoding="utf-8"))

CODE2NAME = {f["code"]: f["name"] for d in DICT["dimensions"] for f in d["features"]}
NAME2CODE = {f["name"]: f["code"] for d in DICT["dimensions"] for f in d["features"]}
SYN2CODE = {s: f["code"] for d in DICT["dimensions"] for f in d["features"] for s in f["synonyms"]}
CODE2FEAT = {f["code"]: f for d in DICT["dimensions"] for f in d["features"]}
POL = {"正": "正", "负": "负", "中": "中"}
DIMS = [(d["name"], [(f["name"], f["code"]) for f in d["features"]]) for d in DICT["dimensions"]]


def load(path, enc=None):
    df = pd.read_csv(path, encoding=enc, dtype=str) if enc else pd.read_excel(path, dtype=str)
    df["序号"] = pd.to_numeric(df["序号"], errors="coerce")
    df = df[df["序号"].notna()].copy()
    df["序号"] = df["序号"].astype(int)
    df["标注"] = df["标注"].fillna("").astype(str).str.strip()
    df["原文"] = df["原文"].fillna("").astype(str).str.strip()
    return df.set_index("序号")


def humanize(cell):
    out = []
    for part in re.split(r"[;；,，]+", cell or ""):
        part = part.strip()
        if not part or (":" not in part and "：" not in part):
            continue
        name, pol = re.split(r"[:：]", part, maxsplit=1)
        name, pol = name.strip(), pol.strip()
        code = NAME2CODE.get(name) or (name if name in CODE2FEAT else None) or SYN2CODE.get(name)
        if code:
            out.append("%s:%s" % (CODE2NAME[code], pol))
    return "；".join(out)


def main():
    a = load(EVAL / "标注1-175.csv", "gbk")
    b = load(EVAL / "标注176-300条(1).xlsx")

    # ---------- 1. 规范文档 ----------
    teach = [(i, b.at[i, "原文"], b.at[i, "标注"]) for i in range(176, 301) if b.at[i, "标注"] and len(b.at[i, "标注"].split(";")) >= 2][:10]
    dims_md = "\n".join("- **%s**：%s" % (name, "、".join(fn for fn, _ in fts)) for name, fts in DIMS)

    lines = []
    lines.append("# 方面标注规范 v2\n")
    lines.append("## 一、要标什么\n")
    lines.append("把评论里**提到的每一个质量特性**都标出来，并给出针对该特性的态度（正/负/中）。\n")
    lines.append("六维度与特性清单（标的时候用中文名即可）：\n")
    lines.append(dims_md + "\n")
    lines.append("## 二、五条判定规则\n")
    lines.append("1. **标全部，不只标最突出的那个。** 一条评论提到三件事就标三个，这是 v1 与 v2 最大的差别。")
    lines.append("2. **一句话只能算一个特性时，取最直接的那个。** “书很厚实”是内容品质（纸张/装帧），不是做工耐用。")
    lines.append("3. **没有褒贬的客观陈述标“中”。** 如“全书 320 页”“客服说要联系厂家”。")
    lines.append("4. **只是转述、没有自己的态度，也算“中”。** ")
    lines.append("5. **完全没提任何质量特性才留空。** 如“很好”“不错”“满意”，这类不要硬凑。\n")
    lines.append("## 三、十个示例（取自 176—300 段，你之前没标过）\n")
    for i, text, cell in teach:
        lines.append("**例 %d**：%s" % (i, text.replace("\n", " ")[:120]))
        lines.append("→ 标注：`%s`" % humanize(cell))
        lines.append("")
    lines.append("## 四、常见错法（v1 里出现过的）\n")
    lines.append("- 只标了一个：`小巧可爱~实物的感觉要比图片上的好~做工细腻` 只标外观，漏了尺寸手感、与图片相符、做工耐用。")
    lines.append("- 凭印象标：原文没有对应词，但用语义概括去标（如“这本很好”标内容品质）——**这个要标**，它是真实的方面，只是词表抓不到；规范上是对的，别改。")
    lines.append("- 极性写反：`速度快，就是上手不容易` 里性能应该是“中”或“负”，不是“正”。")

    (EVAL / "标注规范v2.md").write_text("\n".join(lines), encoding="utf-8")
    print("写出 标注规范v2.md（示例 %d 条）" % len(teach))

    # ---------- 2. 甲重标表 ----------
    rows = [{"序号": i, "原文": a.at[i, "原文"], "原标注": humanize(a.at[i, "标注"]), "新标注": ""}
            for i in range(1, 176) if i in a.index]
    pd.DataFrame(rows).to_csv(EVAL / "甲重标_1-175.csv", index=False, encoding="utf-8-sig")
    print("写出 甲重标_1-175.csv（%d 行）" % len(rows))

    # ---------- 3. 乙盲标表 ----------
    pool = [i for i in range(51, 176) if i in a.index]
    random.seed(2026)
    pick = sorted(random.sample(pool, min(40, len(pool))))
    rows2 = [{"序号": i, "原文": a.at[i, "原文"], "标注": "", "备注": ""} for i in pick]
    pd.DataFrame(rows2).to_csv(EVAL / "乙盲标_40行.csv", index=False, encoding="utf-8-sig")
    print("写出 乙盲标_40行.csv（%d 行，序号 %d–%d）" % (len(rows2), pick[0], pick[-1]))


if __name__ == "__main__":
    main()

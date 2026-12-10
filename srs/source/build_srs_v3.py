# -*- coding: utf-8 -*-
"""模板编号版装配脚本（V3）。

与 V2.1 的差别只有两处，正文内容仍来自 content_v2_*.py：

1. 编号改成《软件工程》大作业说明书示例的样式——
   一级「一、 引言」、二级「（一） 编写目的」、图表连续编号「图1」「表1」；
   正文中的交叉引用（第 N 章 / N.M 节 / 图 X-Y / 表 X-Y）同步改写。
2. 页眉右侧补上模板里的小校徽 `srs/图片1.png`，横线仍由页眉段落下框线提供。
"""
import copy
import os
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

import build_srs as B
import content_v2_1
import content_v2_2
import content_v2_3

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOGO = os.path.join(ROOT, "图片1.png")
OUT = os.path.join(
    ROOT, "电商商品评论数据挖掘与产品质量管理系统-软件需求规格说明书-模板编号版.docx"
)

CN = "一二三四五六七八九十"
# 版心宽度：21 - 左 2 - 右 2 - 装订线 0.5 = 16.5cm
TEXT_W = 16.5


def cn_num(n):
    if n <= 10:
        return CN[n - 1]
    if n < 20:
        return "十" + CN[n - 11]
    if n % 10 == 0:
        return CN[n // 10 - 1] + "十"
    return CN[n // 10 - 1] + "十" + CN[n % 10 - 1]


# ------------------------------------------------------------------ 编号改写


def iter_texts(b):
    """遍历一个块里所有可能含交叉引用的字符串。"""
    kind = b[0]
    if kind in ("p", "bul", "eq", "h1", "h2", "h3"):
        return [b[1]]
    if kind == "ref":
        return list(b[1])
    if kind == "fig":
        return [b[2]]
    if kind == "tbl":
        out = [b[1]] + list(b[2])
        for row in b[3]:
            out.extend(row)
        return out
    return []


def plan_numbering(blocks):
    """第一遍：按文档顺序登记标题与图表的旧号 → 新号。"""
    chap, sec, cap, eq = {}, {}, {}, {}
    sec_seq = 0
    fig_no = 0
    tbl_no = 0
    for b in blocks:
        kind = b[0]
        if kind == "h1":
            m = re.match(r"^(\d+)\s+(.+)$", b[1])
            if m:
                sec_seq = 0
                chap[m.group(1)] = cn_num(int(m.group(1))) if int(m.group(1)) <= 20 else m.group(1)
        elif kind == "h2":
            m = re.match(r"^(\d+)\.(\d+)\s+(.+)$", b[1])
            if m:
                sec_seq += 1
                sec["%s.%s" % (m.group(1), m.group(2))] = ("（%s）" % cn_num(sec_seq), m.group(3))
        elif kind in ("fig", "tbl"):
            caption = b[2] if kind == "fig" else b[1]
            if not caption:
                continue
            m = re.match(r"^([表图])\s*(\d+)-(\d+)\s*(.*)$", caption) or re.match(
                r"^([表图])\s*([A-B])-(\d+)\s*(.*)$", caption
            )
            if not m:
                continue
            k = m.group(1)
            key = "%s%s-%s" % (k, m.group(2), m.group(3))
            if k == "图":
                fig_no += 1
                cap[key] = ("图%d" % fig_no, m.group(4))
            else:
                tbl_no += 1
                cap[key] = ("表%d" % tbl_no, m.group(4))
        # 公式号：式（5-1）→ 式（1），按首次出现顺序重排
        for text in iter_texts(b):
            if not isinstance(text, str):
                continue
            for m in re.finditer(r"式（(\d+)-(\d+)）", text):
                k = "%s-%s" % (m.group(1), m.group(2))
                if k not in eq:
                    eq[k] = len(eq) + 1
    return chap, sec, cap, eq


def make_ref_fixer(chap, sec, cap, eq):
    def fix(s):
        if not isinstance(s, str) or not s:
            return s
        s = re.sub(
            r"式（(\d+)-(\d+)）",
            lambda m: "式（%d）" % eq["%s-%s" % (m.group(1), m.group(2))]
            if "%s-%s" % (m.group(1), m.group(2)) in eq
            else m.group(0),
            s,
        )
        s = re.sub(
            r"([表图])\s*(\d+)-(\d+)",
            lambda m: cap.get("%s%s-%s" % (m.group(1), m.group(2), m.group(3)), m.group(0))[0]
            if cap.get("%s%s-%s" % (m.group(1), m.group(2), m.group(3)))
            else m.group(0),
            s,
        )
        s = re.sub(
            r"([表图])\s*([A-B])-(\d+)",
            lambda m: cap.get("%s%s-%s" % (m.group(1), m.group(2), m.group(3)), m.group(0))[0]
            if cap.get("%s%s-%s" % (m.group(1), m.group(2), m.group(3)))
            else m.group(0),
            s,
        )
        s = re.sub(
            r"第\s*(\d+)\s*章",
            lambda m: "第" + chap.get(m.group(1), m.group(1)) + "章",
            s,
        )
        s = re.sub(
            r"(第\s*)?(\d+)\.(\d+)\s*节",
            lambda m: "“%s”一节" % sec["%s.%s" % (m.group(2), m.group(3))][1]
            if "%s.%s" % (m.group(2), m.group(3)) in sec
            else m.group(0),
            s,
        )
        return s

    return fix


POLISH = {
    # 改写后“一节”与后文动词重复，去掉尾巴
    "“可维护性需求”一节可维护性要求": "“可维护性需求”一节的要求",
}


def rewrite(blocks, chap, sec, cap, eq):
    """第二遍：改写标题、图表题与正文中的交叉引用。"""
    fix = make_ref_fixer(chap, sec, cap, eq)
    eq_seq = 0

    def cap_of(s):
        if not s:
            return s
        m = re.match(r"^([表图])\s*(\d+)-(\d+)\s*(.*)$", s) or re.match(
            r"^([表图])\s*([A-B])-(\d+)\s*(.*)$", s
        )
        if not m:
            return s
        entry = cap.get("%s%s-%s" % (m.group(1), m.group(2), m.group(3)))
        return "%s  %s" % (entry[0], entry[1]) if entry else s

    out = []
    for b in blocks:
        b = list(b)
        kind = b[0]
        if kind == "h1":
            m = re.match(r"^(\d+)\s+(.+)$", b[1])
            if m:
                b[1] = "%s、 %s" % (chap.get(m.group(1), m.group(1)), m.group(2))
        elif kind == "h2":
            m = re.match(r"^(\d+)\.(\d+)\s+(.+)$", b[1])
            if m:
                label = sec.get("%s.%s" % (m.group(1), m.group(2)))
                if label:
                    b[1] = "%s %s" % (label[0], m.group(3))
        elif kind == "fig":
            b[2] = cap_of(b[2])
        elif kind == "tbl":
            b[1] = cap_of(b[1])
            b[2] = [fix(x) for x in b[2]]
            b[3] = [[fix(c) for c in row] for row in b[3]]
        elif kind in ("p", "bul"):
            b[1] = fix(b[1])
            for old, new in POLISH.items():
                b[1] = b[1].replace(old, new)
        elif kind == "eq":
            # 公式：过长的在“，”处折成两行；右侧加连续编号，带 ≈ 的是算例不编号
            text = fix(b[1])
            lines = [text]
            if "≈" not in text and _text_width(text) > 420 and "，  " in text:
                head, tail = text.rsplit("，  ", 1)
                lines = [head.rstrip("，").rstrip(), tail.strip()]
            if "≈" not in text:
                eq_seq += 1
                b = ["eq", lines, "（%d）" % eq_seq]
            else:
                b = ["eq", lines]
        elif kind == "ref":
            b[1] = [fix(x) for x in b[1]]
        out.append(tuple(b))
    return out


# ------------------------------------------------------------------ 页眉


def header_with_logo(sec, text):
    """页眉：居中题目 + 右侧小校徽 + 段下横线（与模板一致）。"""
    sec.header_distance = Cm(1.05)
    hdr = sec.header
    hdr.is_linked_to_previous = False
    p = hdr.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    pf.tab_stops.add_tab_stop(Cm(TEXT_W / 2.0), WD_TAB_ALIGNMENT.CENTER)
    pf.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)

    p.add_run().add_tab()
    r = p.add_run(text)
    B.set_font(r, cn="宋体", en="宋体", size=10.5, bold=False, color=B.BLACK)
    p.add_run().add_tab()
    if os.path.exists(LOGO):
        p.add_run().add_picture(LOGO, height=Cm(1.02))

    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "000000")
    pBdr.append(bottom)
    pPr.append(pBdr)


# ------------------------------------------------------------------ 装配


def _text_width(text, size=11):
    """粗测宽度（pt）：汉字宋体、西文 Times New Roman，用于判断公式是否需要折行。"""
    try:
        from PIL import ImageFont

        s = 4
        cn = ImageFont.truetype(r"C:\Windows\Fonts\simsun.ttc", size * s)
        en = ImageFont.truetype(r"C:\Windows\Fonts\times.ttf", size * s)
        w = 0
        for ch in text:
            w += (en if ord(ch) < 0x2E80 else cn).getlength(ch)
        return w / s
    except Exception:
        return len(text) * size * 0.62


def eq_line(doc, text, number=None):
    """公式行：居中放算式，右端放编号；无编号时与正文公式一致。"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(3)
    pf.space_after = Pt(3)
    pf.line_spacing = 1.25
    if number:
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.tab_stops.add_tab_stop(Cm(TEXT_W / 2.0), WD_TAB_ALIGNMENT.CENTER)
        pf.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
        p.add_run().add_tab()
        B.set_font(p.add_run(text), cn="宋体", size=11)
        p.add_run().add_tab()
        B.set_font(p.add_run(number), cn="宋体", size=11)
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        B.set_font(p.add_run(text), cn="宋体", size=11)


def render(doc, blocks, state):
    """渲染正文块；eq 块交给本脚本的编号版渲染。"""
    seg = []
    for b in blocks:
        if b[0] == "eq":
            if seg:
                B.render_blocks(doc, seg, state)
                seg = []
            lines = b[1] if isinstance(b[1], list) else [b[1]]
            num = b[2] if len(b) > 2 else None
            for i, ln in enumerate(lines):
                eq_line(doc, ln, num if i == len(lines) - 1 else None)
        else:
            seg.append(b)
    if seg:
        B.render_blocks(doc, seg, state)


def build():
    blocks = []
    for mod in (content_v2_1, content_v2_2, content_v2_3):
        blocks.extend(copy.deepcopy(list(mod.BLOCKS)))
    chap, sec, cap, eq = plan_numbering(blocks)
    blocks = rewrite(blocks, chap, sec, cap, eq)

    doc = Document()
    B.CHAPTER_BREAK = False
    B.setup_styles(doc)
    B.setup_toc_styles(doc)

    s0 = doc.sections[0]
    B.setup_section(s0, header_text=None, page_field=False)
    B.cover(doc)

    s1 = doc.add_section(WD_SECTION.NEW_PAGE)
    B.setup_section(s1, header_text=None, page_field=True, fmt="upperRoman", start=1)
    header_with_logo(s1, B.HDR)
    fix = make_ref_fixer(chap, sec, cap, eq)
    B.ABSTRACT = [fix(x) for x in B.ABSTRACT]
    B.abstract_page(doc)
    doc.add_page_break()
    B.revision_page(doc)
    doc.add_page_break()
    B.toc_page(doc)

    s2 = doc.add_section(WD_SECTION.NEW_PAGE)
    B.setup_section(s2, header_text=None, page_field=True, fmt="decimal", start=1)
    header_with_logo(s2, B.HDR)
    state = {"h1": 0}
    render(doc, blocks, state)

    cp = doc.core_properties
    cp.title = "电商商品评论数据挖掘与产品质量管理系统 软件需求规格说明书"
    cp.subject = "《软件工程》大作业说明书"
    cp.author = "项目组"
    cp.comments = "需求规格说明书 V3（模板编号版）"

    doc.save(OUT)
    print("saved", OUT)
    print("chapters", len(chap), "sections", len(sec), "captions", len(cap), "eqs", len(eq))
    print("size", os.path.getsize(OUT))


if __name__ == "__main__":
    build()

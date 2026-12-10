# -*- coding: utf-8 -*-
"""生成《软件需求分析规格说明书》Word 文档。"""
import os
import copy
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(os.path.dirname(HERE), "figures")
DOCS = os.path.dirname(HERE)
OUT = os.path.join(
    DOCS, "电商商品评论数据挖掘与产品质量管理系统-软件需求规格说明书.docx"
)

BLACK = RGBColor(0, 0, 0)
GRAY = RGBColor(0x40, 0x40, 0x40)
NAVY = RGBColor(0x1F, 0x38, 0x64)

TEXT_W = 15.4  # 版心宽度 cm
CHAPTER_BREAK = True  # 每章另起一页；精简版可置 False 以压缩页数
CENTER = WD_ALIGN_PARAGRAPH.CENTER
LEFT = WD_ALIGN_PARAGRAPH.LEFT
RIGHT = WD_ALIGN_PARAGRAPH.RIGHT
JUST = WD_ALIGN_PARAGRAPH.JUSTIFY


# ------------------------------------------------------------------ 基础工具
def set_font(run, cn="宋体", en="Times New Roman", size=12, bold=False, color=None):
    run.font.name = en
    run.font.size = Pt(size)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), en)
    rFonts.set(qn("w:hAnsi"), en)
    rFonts.set(qn("w:eastAsia"), cn)
    rFonts.set(qn("w:cs"), en)


def add_rich(p, text, size=12, cn="宋体", color=None, base_bold=False):
    """支持 **粗体** 标记的行内富文本。"""
    parts = text.split("**")
    for i, seg in enumerate(parts):
        if not seg:
            continue
        r = p.add_run(seg)
        set_font(r, cn=cn, size=size, bold=(base_bold or i % 2 == 1), color=color)


def para(doc, text="", align=JUST, indent=True, size=12, cn="宋体",
         space_before=0, space_after=0, line=1.35, bold=False, color=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    p.alignment = align
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if line == 1.5:
        pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    elif line < 3:
        pf.line_spacing = line
    else:
        pf.line_spacing = Pt(line)
    pf.first_line_indent = Cm(0.85) if indent else Cm(0)
    if text:
        add_rich(p, text, size=size, cn=cn, color=color, base_bold=bold)
    return p


def heading(doc, text, level=1):
    p = doc.add_paragraph(style="Heading %d" % level)
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run(text)
    if level == 1:
        set_font(r, cn="黑体", en="Arial", size=16, bold=True, color=BLACK)
    elif level == 2:
        set_font(r, cn="黑体", en="Arial", size=14, bold=True, color=BLACK)
    else:
        set_font(r, cn="黑体", en="Arial", size=12, bold=True, color=BLACK)
    return p


def plain_title(doc, text, size=16, before=0, after=18):
    p = doc.add_paragraph()
    p.alignment = CENTER
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run(text)
    set_font(r, cn="黑体", en="Arial", size=size, bold=True)
    return p


def bullet(doc, text, size=12):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.85)
    pf.first_line_indent = Cm(-0.0)
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    add_rich(p, text, size=size)
    return p


def caption(doc, text, before=3, after=9):
    p = doc.add_paragraph()
    p.alignment = CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.first_line_indent = Cm(0)
    pf.line_spacing = Pt(16)
    r = p.add_run(text)
    set_font(r, cn="黑体", en="Arial", size=10.5, bold=False, color=BLACK)
    return p


def figure(doc, fname, cap, width_cm=15.2):
    p = doc.add_paragraph()
    p.alignment = CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    p.add_run().add_picture(os.path.join(FIG, fname), width=Cm(width_cm))
    caption(doc, cap, before=4, after=8)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hexcolor)
    tcPr.append(sh)


def cell_text(cell, text, bold=False, size=10.5, align=LEFT, cn="宋体"):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = cell.paragraphs[0]
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(1.5)
    pf.space_after = Pt(1.5)
    pf.first_line_indent = Cm(0)
    pf.line_spacing = Pt(12)
    for seg_i, seg in enumerate(str(text).split("\n")):
        if seg_i:
            p = cell.add_paragraph()
            p.alignment = align
            pf = p.paragraph_format
            pf.space_before = Pt(0)
            pf.space_after = Pt(2)
            pf.first_line_indent = Cm(0)
            pf.line_spacing = Pt(12)
        add_rich(p, seg, size=size, cn=cn, base_bold=bold)


def table(doc, cap, headers, rows, widths, size=9.5, center_cols=(), header_fill="D8E4F3"):
    if cap:
        cp = caption(doc, cap, before=8, after=3)
        cp.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)

    hdr = t.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trPr.append(th)
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Cm(widths[i])
        cell_text(c, h, bold=True, size=size, align=CENTER, cn="黑体")
        shade(c, header_fill)

    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].width = Cm(widths[i])
            cell_text(cells[i], v, size=size,
                      align=CENTER if i in center_cols else LEFT)
    # 单元格垂直居中 + 行首列宽固定；行内禁止跨页拆分
    for row in t.rows:
        for i, c in enumerate(row.cells):
            c.width = Cm(widths[i])
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        trPr.append(cs)
    # 表头与其后一行同页，避免只剩表头
    for c in hdr.cells:
        for p in c.paragraphs:
            p.paragraph_format.keep_with_next = True
    if len(t.rows) > 1:
        for c in t.rows[1].cells:
            for p in c.paragraphs:
                p.paragraph_format.keep_with_next = True
    return t


def add_field(par, instr, placeholder=""):
    r1 = par.add_run()
    f1 = OxmlElement("w:fldChar")
    f1.set(qn("w:fldCharType"), "begin")
    r1._r.append(f1)
    r2 = par.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instr
    r2._r.append(it)
    r3 = par.add_run()
    f2 = OxmlElement("w:fldChar")
    f2.set(qn("w:fldCharType"), "separate")
    r3._r.append(f2)
    r4 = par.add_run()
    t = OxmlElement("w:t")
    t.text = placeholder
    r4._r.append(t)
    r5 = par.add_run()
    f3 = OxmlElement("w:fldChar")
    f3.set(qn("w:fldCharType"), "end")
    r5._r.append(f3)
    for r in (r1, r2, r3, r4, r5):
        set_font(r, size=10.5)


def set_pg_num(section, fmt=None, start=None):
    sectPr = section._sectPr
    old = sectPr.find(qn("w:pgNumType"))
    if old is not None:
        sectPr.remove(old)
    el = OxmlElement("w:pgNumType")
    if fmt:
        el.set(qn("w:fmt"), fmt)
    if start is not None:
        el.set(qn("w:start"), str(start))
    sectPr.append(el)


def setup_section(sec, header_text=None, page_field=True, fmt="decimal", start=1):
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(2.8)
    sec.right_margin = Cm(2.6)
    sec.header_distance = Cm(1.5)
    sec.footer_distance = Cm(1.6)
    set_pg_num(sec, fmt=fmt, start=start)

    sec.header.is_linked_to_previous = False
    hp = sec.header.paragraphs[0]
    hp.alignment = RIGHT
    hp.paragraph_format.space_after = Pt(2)
    if header_text:
        r = hp.add_run(header_text)
        set_font(r, cn="宋体", size=9, color=RGBColor(0x59, 0x59, 0x59))
        pPr = hp._p.get_or_add_pPr()
        pBdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:space"), "1")
        bottom.set(qn("w:color"), "A6A6A6")
        pBdr.append(bottom)
        pPr.append(pBdr)

    sec.footer.is_linked_to_previous = False
    fp = sec.footer.paragraphs[0]
    fp.alignment = CENTER
    fp.paragraph_format.space_before = Pt(2)
    if page_field:
        add_field(fp, " PAGE ", "1")


def setup_styles(doc):
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    pf = st.paragraph_format
    pf.line_spacing = 1.4
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(0.85)

    conf = {1: (18, 12, True), 2: (14, 8, False), 3: (8, 4, False)}
    for lvl, (before, after, pb) in conf.items():
        s = doc.styles["Heading %d" % lvl]
        s.font.name = "Arial"
        s.font.size = Pt({1: 16, 2: 14, 3: 12}[lvl])
        s.font.bold = True
        s.font.color.rgb = BLACK
        s.element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        p = s.paragraph_format
        p.space_before = Pt(before)
        p.space_after = Pt(after)
        p.line_spacing = 1.25
        p.keep_with_next = True
        p.first_line_indent = Cm(0)
        if lvl == 1:
            p.alignment = CENTER
        else:
            p.alignment = LEFT


# ------------------------------------------------------------------ 文档装配
HDR = "电商商品评论数据挖掘与产品质量管理系统　软件需求分析规格说明书"


def cline(doc, text, size=12, cn="黑体", before=0, after=0, color=BLACK, bold=False):
    p = doc.add_paragraph()
    p.alignment = CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    set_font(p.add_run(text), cn=cn, size=size, bold=bold, color=color)
    return p


def no_borders(t):
    tblPr = t._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:%s" % edge)
        el.set(qn("w:val"), "none")
        el.set(qn("w:sz"), "0")
        el.set(qn("w:space"), "0")
        borders.append(el)
    tblPr.append(borders)


def cover(doc):
    cline(doc, "软件工程课程设计", 18, "黑体", before=54, after=40)
    cline(doc, "电商商品评论数据挖掘与", 26, "黑体", before=0, after=8)
    cline(doc, "产品质量管理系统", 26, "黑体", before=0, after=30)
    cline(doc, "软件需求分析规格说明书", 21, "黑体", before=0, after=10)
    cline(doc, "Software Requirements Specification", 11, "Times New Roman",
          before=0, after=62, color=GRAY)

    info = [("学　　院", "____________"), ("专　　业", "____________"),
            ("班　　级", "____________"), ("学　　号", "____________"),
            ("姓　　名", "____________"), ("指导教师", "陈纪龙")]
    t = doc.add_table(rows=len(info), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    no_borders(t)
    for i, (k, v) in enumerate(info):
        c0, c1 = t.rows[i].cells
        c0.width = Cm(3.6)
        c1.width = Cm(5.8)
        cell_text(c0, k, size=12, align=RIGHT)
        cell_text(c1, v, size=12, align=CENTER)
        for c in (c0, c1):
            c.paragraphs[0].paragraph_format.line_spacing = Pt(26)
    cline(doc, "2026 年 10 月", 14, "宋体", before=56, after=0)


def revision_page(doc):
    cline(doc, "修 订 记 录", 16, "黑体", before=6, after=18)
    rows = [
        ["V0.1", "2026-10-10", "需求调研与用例建模，形成功能需求初稿", "项目组"],
        ["V0.8", "2026-10-20", "补充非功能需求、数据需求与接口需求", "项目组"],
        ["V1.0", "2026-10-28", "完善验收标准与开发计划，评审后定稿", "项目组"],
    ]
    table(doc, "", ["版本", "日期", "修订说明", "修订人"], rows,
          [2.0, 3.2, 8.2, 2.0], center_cols=(0, 1, 3))


def toc_page(doc):
    cline(doc, "目　　录", 16, "黑体", before=6, after=18)
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    add_field(p, r' TOC \o "1-2" \h \z \u ', "【请在 Word 中更新域以生成目录】")


def setup_toc_styles(doc):
    from docx.enum.style import WD_STYLE_TYPE
    for name, size, ind in (("TOC 1", 11, 0.0), ("TOC 2", 10.5, 0.7)):
        try:
            s = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        except Exception:
            continue
        s.font.name = "Times New Roman"
        s.font.size = Pt(size)
        s.font.bold = name == "TOC 1"
        s.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        pf = s.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.left_indent = Cm(ind)
        pf.space_before = Pt(2)
        pf.space_after = Pt(2)
        pf.line_spacing = 1.0


def render_blocks(doc, blocks, state):
    for b in blocks:
        kind = b[0]
        if kind == "h1":
            if state["h1"] and CHAPTER_BREAK:
                doc.add_page_break()
            state["h1"] += 1
            heading(doc, b[1], 1)
        elif kind == "h2":
            heading(doc, b[1], 2)
        elif kind == "h3":
            heading(doc, b[1], 3)
        elif kind == "p":
            para(doc, b[1])
        elif kind == "bul":
            bullet(doc, b[1])
        elif kind == "fig":
            figure(doc, b[1], b[2], min(b[3], 15.2) if len(b) > 3 else 15.0)
        elif kind == "tbl":
            cols = tuple(b[5]) if len(b) > 5 else ()
            table(doc, b[1], b[2], b[3], b[4], center_cols=cols)
            sp = doc.add_paragraph()
            sp.paragraph_format.space_before = Pt(0)
            sp.paragraph_format.space_after = Pt(0)
            sp.paragraph_format.first_line_indent = Cm(0)
            sp.paragraph_format.line_spacing = Pt(8)
            set_font(sp.add_run(""), size=4)
        elif kind == "ref":
            for line in b[1]:
                p = para(doc, line, indent=False, size=10.5)
                pf = p.paragraph_format
                pf.left_indent = Cm(0.85)
                pf.first_line_indent = Cm(-0.85)
                pf.line_spacing = 1.25
                pf.space_after = Pt(2)
        elif kind == "eq":
            p = doc.add_paragraph()
            p.alignment = CENTER
            pf = p.paragraph_format
            pf.first_line_indent = Cm(0)
            pf.space_before = Pt(3)
            pf.space_after = Pt(3)
            set_font(p.add_run(b[1]), cn="宋体", size=11)
        else:
            raise ValueError("unknown block: %r" % (kind,))


def build():
    import content1, content2, content3
    doc = Document()
    setup_styles(doc)
    setup_toc_styles(doc)

    s0 = doc.sections[0]
    setup_section(s0, header_text=None, page_field=False)
    cover(doc)

    s1 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section(s1, header_text=HDR, page_field=True, fmt="lowerRoman", start=1)
    revision_page(doc)
    doc.add_page_break()
    toc_page(doc)

    s2 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section(s2, header_text=HDR, page_field=True, fmt="decimal", start=1)
    state = {"h1": 0}
    for mod in (content1, content2, content3):
        render_blocks(doc, mod.BLOCKS, state)

    cp = doc.core_properties
    cp.title = "电商商品评论数据挖掘与产品质量管理系统 软件需求分析规格说明书"
    cp.subject = "软件工程课程设计"
    cp.author = "项目组"
    cp.comments = "需求规格说明书 V1.0"

    doc.save(OUT)
    return OUT, state["h1"]


if __name__ == "__main__":
    path, n = build()
    print("saved", path)
    print("h1 count", n)
    print("size", os.path.getsize(path))

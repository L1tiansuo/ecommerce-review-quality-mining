# -*- coding: utf-8 -*-
"""生成《软件需求规格说明书》Word 文档。"""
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
    DOCS, "电商商品评论数据挖掘与产品质量管理系统-软件需求规格说明书（旧版）.docx"
)

BLACK = RGBColor(0, 0, 0)
GRAY = RGBColor(0x40, 0x40, 0x40)
NAVY = RGBColor(0x1F, 0x38, 0x64)

TEXT_W = 16.5  # 版心宽度 cm（A4 21 − 左右边距 2×2 − 装订线 0.5）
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
         space_before=0, space_after=0, line=1.25, bold=False, color=None):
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


def caption(doc, text, before=6, after=12):
    """图题（图下）/ 表题（表上）：宋体五号居中，单倍行距。"""
    p = doc.add_paragraph()
    p.alignment = CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    r = p.add_run(text)
    set_font(r, cn="宋体", en="Times New Roman", size=10.5, bold=False, color=BLACK)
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
    caption(doc, cap, before=6, after=12)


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
        cp = caption(doc, cap, before=6, after=6)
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


def add_field(par, instr, placeholder="", cn="宋体", bold=False, en="Times New Roman"):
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
        set_font(r, cn=cn, en=en, size=10.5, bold=bold)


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
    """页面按说明书模板：上下 2.5cm、左右 2cm、装订线 0.5cm；页码五号黑体加粗居中。"""
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)
    sec.header_distance = Cm(1.5)
    sec.footer_distance = Cm(1.5)
    pgmar = sec._sectPr.find(qn("w:pgMar"))
    if pgmar is not None:
        pgmar.set(qn("w:gutter"), str(int(Cm(0.5).twips)))
    set_pg_num(sec, fmt=fmt, start=start)

    # 页眉按模板：宋体五号居中，段下一条 0.75 磅黑色单横线；封面节留空
    sec.header.is_linked_to_previous = False
    hp = sec.header.paragraphs[0]
    hp.alignment = CENTER
    hpf = hp.paragraph_format
    hpf.space_before = Pt(0)
    hpf.space_after = Pt(0)
    hpf.first_line_indent = Cm(0)
    hpf.line_spacing = 1.0
    if header_text:
        r = hp.add_run(header_text)
        set_font(r, cn="宋体", en="宋体", size=10.5, bold=False, color=BLACK)
        pPr = hp._p.get_or_add_pPr()
        pBdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:space"), "1")
        bottom.set(qn("w:color"), "000000")
        pBdr.append(bottom)
        pPr.append(pBdr)

    sec.footer.is_linked_to_previous = False
    fp = sec.footer.paragraphs[0]
    fp.alignment = CENTER
    fp.paragraph_format.space_before = Pt(2)
    if page_field:
        add_field(fp, " PAGE ", "1", cn="黑体", bold=True, en="黑体")


def setup_styles(doc):
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    pf = st.paragraph_format
    pf.line_spacing = 1.25
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(0.85)

    # 模板：一级 黑体三号(16) 居中 段前 24 / 段后 18；二级 黑体四号(14) 段前 24 / 段后 6；
    #       三级 黑体小四(12) 段前 12 / 段后 6；三者均单倍行距。
    conf = {1: (24, 18), 2: (24, 6), 3: (12, 6)}
    for lvl, (before, after) in conf.items():
        s = doc.styles["Heading %d" % lvl]
        s.font.name = "Arial"
        s.font.size = Pt({1: 16, 2: 14, 3: 12}[lvl])
        s.font.bold = True
        s.font.color.rgb = BLACK
        s.element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        p = s.paragraph_format
        p.space_before = Pt(before)
        p.space_after = Pt(after)
        p.line_spacing = 1.0
        p.keep_with_next = True
        p.first_line_indent = Cm(0)
        if lvl == 1:
            p.alignment = CENTER
        else:
            p.alignment = LEFT


# ------------------------------------------------------------------ 文档装配
# 页眉文字：模板占位为「大作业（题目）」，正文与前置部分填题目，封面留空
HDR = "电商商品评论数据挖掘与产品质量管理系统"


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
    """封面按《软件工程》大作业说明书模板：校徽 + 说明书名 + 题目 + 五项信息 + 时间。"""
    p = doc.add_paragraph()
    p.alignment = CENTER
    p.paragraph_format.space_before = Pt(72)
    p.paragraph_format.space_after = Pt(28)
    p.paragraph_format.first_line_indent = Cm(0)
    p.add_run().add_picture(os.path.join(FIG, "tpl_logo.png"), width=Cm(13.4))

    cline(doc, "《软件工程》大作业说明书", 26, "黑体", before=0, after=40, bold=True)
    cline(doc, "电商商品评论数据挖掘", 20, "黑体", before=0, after=6, bold=True)
    cline(doc, "与产品质量管理系统", 20, "黑体", before=0, after=16, bold=True)
    cline(doc, "软件需求规格说明书", 15, "宋体", before=0, after=48)

    info = [("姓　　名", "____________"), ("学　　号", "____________"),
            ("教　　师", "陈纪龙"), ("学　　院", "____________"),
            ("班　　级", "____________"), ("时　　间", "2026 年 12 月")]
    t = doc.add_table(rows=len(info), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    no_borders(t)
    for i, (k, v) in enumerate(info):
        c0, c1 = t.rows[i].cells
        c0.width = Cm(3.4)
        c1.width = Cm(6.0)
        cell_text(c0, k + "：", size=12, align=RIGHT)
        cell_text(c1, v, size=12, align=CENTER)
        for c in (c0, c1):
            c.paragraphs[0].paragraph_format.line_spacing = Pt(28)


ABSTRACT = [
    "电商平台的商品评论规模已远超人工处理能力，质量部门的人工抽检覆盖率通常不足百分之一，"
    "星级评分粒度粗且容易被刷单操纵，评论所反映的问题又缺少从发现到整改的结构化闭环。"
    "本文以“把非结构化评论转化为可比较、可追溯的质量度量”为主线，设计并实现电商商品评论数据挖掘"
    "与产品质量管理系统，覆盖数据接入与治理、评论挖掘、质量指数、预警处置与可视化报表五个模块。",

    "系统采用前后端分离加独立算法服务的三段式架构。挖掘层以方面级情感分析把评论拆解到商品质量、"
    "外观设计、物流配送、客服服务、性价比、包装完好六个维度，方面识别采用“特性词表并逻辑回归”的"
    "混合方案，情感分类采用字符 n-gram 特征与线性核支持向量机。指数层在维度得分上叠加时间衰减、"
    "刷评折扣与基于品类先验的收缩估计，合成 0—100 的质量指数：样本稀疏时由先验兜底，证据充足时"
    "先验自动退让，使小样本商品不因证据少而剧烈跳动。预警层以综合指数、单维得分、七日差评率环比、"
    "近七日疑似刷评占比与相邻期维度跌幅五条规则分级，同一商品的多条命中合并为一条并取最高级，"
    "七日内只升级、不重复。",

    "系统在 1,120 个商品、125,720 条评论的数据集上完成端到端验证：方面识别特性级精确率 0.721、"
    "召回率 0.720，情感分类二分类宏平均 F1 为 0.943，全量扫描生成预警 349 条，重复执行结果一致。"
    "实践表明，在缺乏大规模标注数据的课程周期内，以可解释规则与弱监督方法为主的方案能够给出"
    "可复算的质量度量，并为后续的算法增强留出接口。",
]

KEYWORDS = "方面级情感分析，质量指数，收缩估计，弱监督标注，分级预警"


def abstract_page(doc):
    """摘要页：中文摘要（黑体小二号加粗，同模板）+ 三段正文（小四、行距 20 磅）+ 关键词；题目由页眉承担。"""
    cline(doc, "中文摘要", 18, "黑体", before=6, after=18, bold=True)
    for seg in ABSTRACT:
        para(doc, seg, line=20, indent=True)
    para(doc, "**关键词**：" + KEYWORDS, line=20, indent=True)


def revision_page(doc):
    cline(doc, "修 订 记 录", 16, "黑体", before=6, after=18)
    rows = [
        ["V0.1", "2026-10-10", "需求调研与用例建模，形成功能需求初稿", "项目组"],
        ["V0.8", "2026-10-20", "补充非功能需求、数据需求与接口需求", "项目组"],
        ["V1.0", "2026-10-28", "完善验收标准与开发计划，评审后定稿", "项目组"],
        ["V2.0", "2026-10-31", "按 4 人 8 周条件裁剪：模块 8→5、功能需求 42→21，指标与排期同步调整", "项目组"],
        ["V2.1", "2026-11-30", "指标与阈值改为实测值：指数分位带、预警阈值按分布重标定、方面词表升到 v2", "项目组"],
        ["V2.2", "2026-12-08", "补充标注规范与评测口径，界面插图替换为系统运行实拍", "项目组"],
        ["V2.3", "2026-12-10", "补充分工与源代码的对应关系", "项目组"],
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
        elif kind == "h1o":
            # 不编号的一级标题（参考文献、附录）：黑体小二号加粗居中，段前 24 段后 18，另起一页
            if state["h1"]:
                doc.add_page_break()
            p = heading(doc, b[1], 1)
            for r in p.runs:
                set_font(r, cn="黑体", en="Arial", size=18, bold=True, color=BLACK)
            p.paragraph_format.space_before = Pt(24)
            p.paragraph_format.space_after = Pt(18)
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
                p = para(doc, line, indent=False, size=12, align=LEFT)
                pf = p.paragraph_format
                pf.left_indent = Cm(0.85)
                pf.first_line_indent = Cm(-0.85)
                pf.line_spacing = Pt(16)
                pf.space_before = Pt(0)
                pf.space_after = Pt(0)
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
    cp.title = "电商商品评论数据挖掘与产品质量管理系统 软件需求规格说明书"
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

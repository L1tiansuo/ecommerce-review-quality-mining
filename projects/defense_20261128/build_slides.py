# -*- coding: utf-8 -*-
"""生成 35 页答辩 PPT 的 SVG（白底学术极简，正文宋体）。

版式约定
--------
每页固定四个根级区域，互不重叠：
  head  72,44,1136,36      左上章节标签、右上章节内页序
  title 72,96,1136,76      标题与青绿短线
  body  72,190,1136,466    内容
  foot  72,676,1136,30     来源与全篇页码

文字不再手写断行：所有段落经 wrap() 按实测字宽折行，
因此不会出现半字断行、越框与相互压字。
"""
import html
import os
import re

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "svg_output")

INK, GRAY, BRAND, ACC, BLUE, DIV, PALE = (
    "#1F2328", "#5A6672", "#0C8778", "#D9822B", "#2F5597", "#E3E8E6", "#F5F7F6")
HEI = "SimHei, Arial, sans-serif"
SONG = "Times New Roman, SimSun, 宋体, serif"
SERIF = "Cambria, Times New Roman, serif"

LEFT, RIGHT, TOP, BOTTOM = 72, 1208, 190, 656

# ---------------------------------------------------------------- 字宽测量
_FONT_CACHE = {}
_WARN = []

_FONT_FILES = {
    "song": (r"C:\Windows\Fonts\simsun.ttc", 0),
    "hei": (r"C:\Windows\Fonts\simhei.ttf", 0),
    "serif": (r"C:\Windows\Fonts\cambria.ttc", 0),
}


def _font_key(family):
    if "SimHei" in family:
        return "hei"
    if "Cambria" in family:
        return "serif"
    return "song"


def _font(size, family):
    key = (_font_key(family), int(round(size)))
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    font = None
    try:
        from PIL import ImageFont
        path, idx = _FONT_FILES[key[0]]
        font = ImageFont.truetype(path, key[1], index=idx)
    except Exception:
        font = None
    _FONT_CACHE[key] = font
    return font


def tw(text, size, family=SONG):
    """返回字符串渲染宽度；缺少字体时按中英混排估算。"""
    text = str(text)
    font = _font(size, family)
    if font is not None:
        return float(font.getlength(text))
    total = 0.0
    for ch in text:
        if ord(ch) < 128:
            total += 0.52 * size
        else:
            total += size
    return total


NO_START = "，。、；：？！）】》”』…·%,.;:?!)]}"
NO_END = "（【《“‘([{"


def wrap(text, width, size=22, family=SONG):
    """按实测宽度折行；"|" 为人为断行点，西文词不拆，遵守简单避头尾。"""
    width = width * 0.90  # 预留导出头寸，避免 PPT 端字宽上浮后越框
    text = str(text)
    if "|" in text:
        lines, cur = [], ""
        for seg in [s for s in text.split("|") if s]:
            cand = cur + seg
            if cur and tw(cand, size, family) > width:
                lines.append(cur)
                cur = seg
            else:
                cur = cand
        if cur:
            lines.append(cur)
        out = []
        for ln in lines:
            out.extend(_wrap_chars(ln, width, size, family))
        return out
    return _wrap_chars(text, width, size, family)


def _wrap_chars(text, width, size, family):
    tokens = re.findall(r"[A-Za-z0-9_.%/+\-–—]+|.", text)
    lines, cur = [], ""
    for tk in tokens:
        cand = cur + tk
        if cur and tw(cand, size, family) > width:
            if tk and tk[0] in NO_START:
                cur = cand
                lines.append(cur)
                cur = ""
                continue
            if cur[-1] in NO_END and len(cur) > 1:
                lines.append(cur[:-1])
                cur = cur[-1] + tk
                continue
            lines.append(cur)
            cur = tk
        else:
            cur = cand
    if cur:
        lines.append(cur)
    if not lines:
        lines = [""]
    for ln in lines:
        if tw(ln, size, family) > width * 1.14:
            _WARN.append("单行超宽: %s" % ln[:18])
    return lines


def stack(x, y, texts, w, size=22, lh=34, gap=14, color=INK, limit=BOTTOM):
    """多段落纵向堆叠：按实际行数推进，段间留 gap，杜绝段间压字。"""
    out, yy = [], y
    for t in texts:
        lines = wrap(t, w, size)
        out.append(P(x, yy, lines, size, color, lh))
        yy += (len(lines) - 1) * lh + lh + gap
    if yy - lh - gap > limit:
        _WARN.append("段落堆叠越界: %.0f>%s" % (yy, limit))
    return "".join(out)


def esc(t):
    return html.escape(str(t), quote=False)


def _track(x, y, text, size, family, anchor):
    w = tw(text, size, family)
    if anchor == "start":
        x0, x1 = x, x + w
    elif anchor == "end":
        x0, x1 = x - w, x
    else:
        x0, x1 = x - w / 2.0, x + w / 2.0
    if x0 < LEFT - 2 or x1 > RIGHT + 8:
        _WARN.append("出边界: x=%.0f..%.0f %s" % (x0, x1, str(text)[:16]))


def T(x, y, text, size=22, fill=INK, anchor="start", bold=False, family=SONG, ls=None):
    extra = ' letter-spacing="%s"' % ls if ls else ""
    w = ' font-weight="700"' if bold else ""
    _track(x, y, text, size, family, anchor)
    return ('<text x="%s" y="%s" font-size="%s" fill="%s" text-anchor="%s" '
            'font-family="%s"%s%s>%s</text>' % (x, y, size, fill, anchor, family, w, extra, esc(text)))


def P(x, y, lines, size=22, fill=INK, lh=34, anchor="start", bold=False, family=SONG):
    head = esc(lines[0])
    spans = "".join('<tspan x="%s" dy="%s">%s</tspan>' % (x, lh, esc(t)) for t in lines[1:])
    w = ' font-weight="700"' if bold else ""
    _track(x, y, lines[0], size, family, anchor)
    for t in lines[1:]:
        _track(x, y, t, size, family, anchor)
    return ('<text x="%s" y="%s" font-size="%s" fill="%s" text-anchor="%s" '
            'font-family="%s"%s>%s%s</text>' % (x, y, size, fill, anchor, family, w, head, spans))


def R(x, y, w, h, fill="none", stroke=None, sw=1, dash=None):
    s = ' fill="%s"' % fill
    if stroke:
        s += ' stroke="%s" stroke-width="%s"' % (stroke, sw)
    if dash:
        s += ' stroke-dasharray="%s"' % dash
    return '<rect x="%s" y="%s" width="%s" height="%s"%s/>' % (x, y, w, h, s)


def L(x1, y1, x2, y2, color=DIV, sw=1, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s/>' % (
        x1, y1, x2, y2, color, sw, d)


def PATH(d, color=BRAND, sw=1.5, dash=None, fill="none"):
    ds = ' stroke-dasharray="%s"' % dash if dash else ""
    return '<path d="%s" stroke="%s" stroke-width="%s" fill="%s"%s/>' % (d, color, sw, fill, ds)


def TRI(cx, cy, direction="right", size=6, fill=BRAND):
    if direction == "right":
        pts = "%s,%s %s,%s %s,%s" % (cx - size, cy - size, cx + size, cy, cx - size, cy + size)
    elif direction == "up":
        pts = "%s,%s %s,%s %s,%s" % (cx - size, cy + size, cx, cy - size, cx + size, cy + size)
    else:
        pts = "%s,%s %s,%s %s,%s" % (cx - size, cy - size, cx + size, cy - size, cx, cy + size)
    return '<polygon points="%s" fill="%s"/>' % (pts, fill)


def IMG(path, x, y, w, h):
    return ('<image href="%s" x="%s" y="%s" width="%s" height="%s" '
            'preserveAspectRatio="xMidYMid slice"/>' % (path, x, y, w, h))


# ---------------------------------------------------------------- 组件
def label(x, y, text, color=GRAY, size=16):
    return T(x, y, text, size, color, ls="1")


def h2(x, y, text, size=28, color=INK):
    return T(x, y, text, size, color, bold=True, family=HEI)


def para(x, y, text, w, size=22, lh=34, color=INK, limit=BOTTOM, family=SONG):
    lines = wrap(text, w, size, family)
    end = y + (len(lines) - 1) * lh
    if end > limit:
        _WARN.append("段落越界: y=%.0f>%s %s" % (end, limit, text[:14]))
    return P(x, y, lines, size, color, lh, family=family)


def bullets(x, y, items, w, size=22, lh=44, color=INK, dot=BRAND, limit=BOTTOM):
    out = []
    for i, it in enumerate(items):
        yy = y + i * lh
        lines = wrap(it, w, size)
        out.append('<circle cx="%s" cy="%s" r="3" fill="%s"/>' % (x + 5, yy - 7, dot))
        if yy + (len(lines) - 1) * lh > limit:
            _WARN.append("列表越界: %s" % it[:14])
        out.append(P(x + 24, yy, lines, size, color, lh))
    return "".join(out)


def band_h(lines, w=1136, size=22):
    if isinstance(lines, str):
        lines = [lines]
    n = sum(len(wrap(ln, w - 48, size)) for ln in lines)
    return 52 + 34 * (n - 1)


def band(y, lines, w=1136, size=22, bg=PALE, color=INK, x=LEFT):
    if isinstance(lines, str):
        lines = [lines]
    out = [R(x, y, w, band_h(lines, w, size), bg)]
    yy = y + 33
    for ln in lines:
        for seg in wrap(ln, w - 48, size):
            out.append(T(x + 24, yy, seg, size, color))
            yy += 34
    return "".join(out)


def table(x, y, cols, rows, widths, size=22, lh=44, head_size=16, accent_row=None,
          align=None):
    """极简表格：横线分隔、无竖线。align 指定某些列的右对齐。"""
    align = align or {}
    out, cx = [], x
    for i, c in enumerate(cols):
        out.append(T(cx + widths[i] - 6 if align.get(i) == "end" else cx, y, c, head_size,
                     GRAY, "end" if align.get(i) == "end" else "start"))
        cx += widths[i]
    out.append(L(x, y + 12, x + sum(widths), y + 12, DIV))
    for ri, row in enumerate(rows):
        yy = y + 12 + (ri + 1) * lh
        cx = x
        for ci, cell in enumerate(row):
            tx = cx + widths[ci] - 6 if align.get(ci) == "end" else cx
            out.append(T(tx, yy, cell, size, ACC if (accent_row is not None and ri == accent_row) else INK,
                         "end" if align.get(ci) == "end" else "start"))
            cx += widths[ci]
        out.append(L(x, yy + 10, x + sum(widths), yy + 10, DIV))
    return "".join(out)


SECTIONS = [
    ("一 · 问题与立论", 3, 6),
    ("二 · 需求与方案", 7, 13),
    ("三 · 关键实现", 14, 25),
    ("四 · 系统实现", 26, 29),
    ("五 · 验证", 30, 33),
    ("六 · 工程与交付", 34, 36),
    ("七 · 结论", 37, 37),
]


def sec_of(num):
    for name, a, b in SECTIONS:
        if a <= num <= b:
            return name, "%d / %d" % (num - a + 1, b - a + 1)
    return "", ""


def page(num, title, body, source, lead=None, accent=None):
    section, pos = sec_of(num)
    parts = ['<svg viewBox="0 0 1280 720" xmlns="http://www.w3.org/2000/svg" '
             'data-pptx-page-role="content" font-family="%s">' % SONG,
             '<rect id="bg" data-pptx-role="background" x="0" y="0" width="1280" height="720" fill="#FFFFFF"/>',

             '<g id="head" data-pptx-bounds="72 44 1136 36">',
             T(LEFT, 68, section, 16, GRAY, ls="1"),
             T(RIGHT, 68, pos, 16, GRAY, "end"),
             '</g>',

             '<g id="title" data-pptx-bounds="72 96 1136 76">',
             T(LEFT, 134, title, 40, INK, bold=True, family=HEI),
             R(LEFT, 150, 48, 3, accent or BRAND),
             '</g>',

             '<g id="body" data-pptx-bounds="72 190 1136 466">']
    if lead:
        parts.append(P(LEFT, 218, wrap(lead, 1096, 22), 22, GRAY, 34))
    parts.append(body)
    parts += ['</g>',

              '<g id="foot" data-pptx-bounds="72 676 1136 30">',
              T(LEFT, 694, source, 16, GRAY),
              T(RIGHT, 694, "%02d" % num, 16, GRAY, "end"),
              '</g>',
              '</svg>']
    return "\n".join(parts)


def save(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg + "\n")


# ---------------------------------------------------------------- 界面示意
# ---------------------------------------------------------------- 页面
def p01():
    parts = ['<svg viewBox="0 0 1280 720" xmlns="http://www.w3.org/2000/svg" '
             'data-pptx-page-role="cover" font-family="%s">' % SONG,
             '<rect id="bg" data-pptx-role="background" x="0" y="0" width="1280" height="720" fill="#FFFFFF"/>',
             '<g id="head" data-pptx-bounds="72 92 1136 44">',
             T(LEFT, 118, "软件工程课程设计 · 答辩汇报", 16, BRAND, ls="2"),
             R(LEFT, 130, 48, 3, BRAND),
             '</g>',
             '<g id="main" data-pptx-bounds="72 190 740 400">']
    parts.append(P(LEFT, 268, ["电商商品评论数据挖掘与", "产品质量管理系统"], 40, INK, 54, bold=True, family=HEI))
    parts.append(T(LEFT, 392, "将非结构化评论转化为可比较、可追溯的质量度量", 28, BRAND))
    parts.append(L(LEFT, 440, 700, 440, DIV))
    parts.append(P(LEFT, 486, ["汇报人：陈俊羽　田一涵　庞浩谦　董理", "指导教师：陈纪龙"], 22, INK, 38))
    parts.append(T(LEFT, 566, "2026 年 11 月", 22, GRAY))
    parts += ['</g>',
              '<g id="figure" data-pptx-bounds="830 190 378 300">',
              T(RIGHT, 300, "12.6 万", 64, BRAND, "end", family=SERIF),
              T(RIGHT, 338, "条真实评论", 16, GRAY, "end"),
              T(RIGHT, 384, "1,120 个商品 · 13 个月跨度", 16, GRAY, "end"),
              T(RIGHT, 412, "300 条人工金标 · Kappa 0.757", 16, GRAY, "end"),
              T(RIGHT, 440, "4 个容器 · 一条命令启动", 16, GRAY, "end"),
              '</g>',
              '<g id="foot" data-pptx-bounds="72 676 1136 30">',
              T(LEFT, 694, "软件工程课程设计 · 电商商品评论数据挖掘与产品质量管理系统", 16, GRAY),
              '</g>',
              '</svg>']
    return "\n".join(parts)


def p02():
    """目录。"""
    b = []
    rows = [("01", "问题与立论", "评论数据为何难以支撑质量决策", "3 — 6"),
            ("02", "需求与方案", "需求来源、模块划分、架构与数据模型", "7 — 13"),
            ("03", "关键实现", "指数构造、模型选型、预警规则与性能优化", "14 — 25"),
            ("04", "系统实现", "四个核心界面的功能与信息组织", "26 — 29"),
            ("05", "验证", "验收结果、标注质量与可复现场景", "30 — 33"),
            ("06", "工程与交付", "容器部署、幂等重灌与交付物", "34 — 36"),
            ("07", "结论", "已达成、尚存局限与分工", "37")]
    y0 = 212
    for i, (n, name, desc, pg) in enumerate(rows):
        y = y0 + i * 60
        b.append(T(LEFT, y, n, 16, BRAND, family=SERIF))
        b.append(T(120, y, name, 24, INK, bold=True, family=HEI))
        b.append(T(400, y, desc, 18, GRAY))
        b.append(T(RIGHT, y, "P" + pg, 16, GRAY, "end"))
        b.append(L(LEFT, y + 18, RIGHT, y + 18, DIV))
    b.append(T(LEFT, 630, "全篇按“问题—方案—实现—验证—交付—结论”推进，页码为全篇页序。", 16, GRAY))
    return page(2, "汇报结构", "".join(b), "全篇 37 页 · 讲解与演示合计约 15 分钟")


def p03():
    b = []
    cols = [("01", "覆盖率不足", "人工抽检比例不足百分之一，|差评多在形成舆情之后|才被察觉。"),
            ("02", "指标失真", "星级粒度粗且易被刷单操纵，|“五星配差评”屡见不鲜。"),
            ("03", "归因困难", "仅知差评数量，不知问题出在|续航、做工还是物流，|整改缺乏靶点。")]
    for i, (n, h, d) in enumerate(cols):
        x = LEFT + i * 400
        b.append(T(x, 340, n, 56, BRAND, family=SERIF))
        b.append(h2(x, 386, h))
        b.append(para(x, 428, d, 320, 22, 34, INK, 520))
    b.append(band(566, "真正的缺口在折算口径：把文本折成可比指标，并让指标变化对应到处置动作。"))
    return page(3, "评论数据无法进入质量决策，症结有三", "".join(b),
                "数据来源：公开数据集探查与场景推演",
                lead="三者叠加，使评论区的信息无法进入质量决策：并非没有数据，而是数据不可用。")


def p04():
    b = []
    b.append(L(640, 262, 640, 560, DIV))
    b.append(label(LEFT, 286, "通用工具所能提供"))
    b.append(h2(LEFT, 336, "描述性统计"))
    b.append(bullets(LEFT, 386, ["词频与词云：高频词不等同于质量问题",
                                 "评分分布：同时受刷单与凑单影响",
                                 "情感极性：单条评论一种极性，拆不到方面",
                                 "趋势曲线：只反映总量，不反映结构变化"], 496, 22, 44, GRAY, GRAY, 560))
    b.append(label(688, 286, "质量指标必须回答的四个问题", BRAND))
    b.append(h2(688, 336, "可归因的质量指标"))
    b.append(bullets(688, 386, ["维度固定：六个质量维度，跨商品可比较",
                                "时间衰减：新近发布的评论权重更高",
                                "样本校正：三条评论不足以支撑结论",
                                "闭环留痕：预警、处置与复评均有记录"], 496, 22, 44, INK, BRAND, 560))
    b.append(band(590, "这四点决定了系统主线：方面级情感 → 质量指数 → 分级预警 → 处置留痕。"))
    return page(4, "通用 BI 可计算统计量，难以给出质量结论", "".join(b),
                "对照依据：GB/T 8567 需求规格框架与方面级情感分析文献",
                lead="通用 BI 与后台报表止步于计数：既不定义质量维度，也不回答整改之后是否变好。")


def p05():
    b = []
    steps = [("01", "数据接入", "导入、清洗、去重|脱敏、错误报告"),
             ("02", "评论挖掘", "情感、方面|刷评概率、关键词"),
             ("03", "质量指数", "六维加权|分级、参数版本"),
             ("04", "分级预警", "五条规则|红橙黄三级"),
             ("05", "处置留痕", "确认、忽略|标记已处理")]
    top, ch = 250, 154
    for i, (n, h, d) in enumerate(steps):
        x = LEFT + i * 234
        edge = BRAND if i == 2 else DIV
        b.append(R(x, top, 200, ch, "none", edge, 2 if i == 2 else 1))
        b.append(T(x + 20, top + 26, n, 16, BRAND))
        b.append(T(x + 20, top + 68, h, 24, INK, bold=True, family=HEI))
        lines = wrap(d, 160, 16)
        b.append(P(x + 20, top + 100, lines, 16, GRAY, 24))
        if i < 4:
            b.append(L(x + 204, top + 76, x + 226, top + 76, BRAND, 1.5))
            b.append(TRI(x + 232, top + 76, "right", 5))
    b.append(PATH("M1108 %d V %d H 172 V %d" % (top + ch, top + ch + 54, top + ch), ACC, 1.5, "6 4"))
    b.append(TRI(172, top + ch - 4, "up", 5, ACC))
    b.append(T(640, top + ch + 76, "处置结果回写，下一周期重新计算", 16, ACC, "middle"))
    b.append(para(LEFT, 540, "每一环节均可单独重跑：更换数据只重跑 01—04，调整预警规则只重跑 04—05，无需重算指数。", 1100, 22, 34, INK, 600))
    b.append(para(LEFT, 574, "算法因此单独部署为进程：算法重启不影响业务，业务发版亦无需重训模型。", 1100, 22, 34, INK, 620))
    return page(5, "从评论到整改，是一条五环节链路", "".join(b),
                "对应需求：FR-01…FR-21；对应模块：M1—M5",
                lead="环节之间只传递结构化结果，因此每一环都可以单独重跑。")


def p06():
    b = []
    b.append(L(640, 258, 640, 584, DIV))
    b.append(label(LEFT, 280, "本期交付 · 18 条必做 + 3 条可选", BRAND))
    b.append(h2(LEFT, 328, "五个模块"))
    rows = [("M1", "数据接入与治理", "4 条"), ("M2", "评论挖掘", "5 条"),
            ("M3", "质量指数", "4 条"), ("M4", "预警与处置", "4 条"),
            ("M5", "可视化报表", "4 条")]
    for i, (n, name, cnt) in enumerate(rows):
        y = 378 + i * 40
        b.append(T(LEFT, y, n, 22, BRAND))
        b.append(T(LEFT + 64, y, name, 22, INK))
        b.append(T(LEFT + 320, y, cnt, 22, INK))
    b.append(para(LEFT, 596, "五项覆盖从接入到呈现的完整闭环。", 500, 22, 34, GRAY, 640))
    b.append(label(688, 280, "明确不做 · 逐项给出理由", ACC))
    b.append(h2(688, 328, "六项被裁剪的能力"))
    cuts = ["工单状态机：需要组织流程配合",
            "整改复评流程：依赖工单，一并裁剪",
            "报表中心：模板管理非核心验证点",
            "细粒度权限：仅保留两级角色",
            "移动端与采集器：合规风险高，演示价值低",
            "多平台接入：数据合规无法保证"]
    for i, it in enumerate(cuts):
        b.append(T(688, 376 + i * 38, it, 22, INK))
    return page(6, "四人八周，先划定不做什么", "".join(b),
                "来源：说明书 2.3 产品范围（MoSCoW）与第 11 章后续演进",
                lead="范围先划定再动手：模块由 8 个裁剪至 5 个，功能需求由 42 条裁剪至 21 条。")


def p07():
    b = []
    src = [("文献与标准", "GB/T 8567 与 IEEE 830 确定文档框架；ABSA 综述确定六维质量特性。", "12 条"),
           ("数据探查", "10cats 与 yf_amazon 的字段与分布，决定哪些指标算得出来。", "5 条"),
           ("场景推演", "质量管理员一日的工作流，决定功能优先级与界面组织。", "4 条")]
    for i, (h, desc, out) in enumerate(src):
        x = LEFT + i * 380
        b.append(L(x, 302, x + 340, 302, DIV))
        b.append(T(x, 288, h, 26, INK, bold=True, family=HEI))
        b.append(para(x, 344, desc, 336, 22, 34, GRAY, 440))
        b.append(T(x, 512, "→ " + out, 28, BRAND, family=SERIF))
    b.append(band(566, "三条线索的交叉结果写入 21 条功能需求，每条需求均可回溯至其中一个来源。"))
    return page(7, "需求来自三条独立线索的交叉验证", "".join(b),
                "来源：说明书第 4 章 需求获取与分析",
                lead="文献定框架，数据定可行性，场景定优先级。")


def p08():
    b = []
    rows = [["M1 数据接入与治理", "导入、清洗、去重、主数据", "FR-01 — FR-04", "4"],
            ["M2 评论挖掘", "情感、方面、刷评、关键词", "FR-05 — FR-09", "5"],
            ["M3 质量指数", "维度得分、收缩、合成、重算", "FR-10 — FR-13", "4"],
            ["M4 预警与处置", "规则配置、扫描、处置、查询", "FR-14 — FR-17", "4"],
            ["M5 可视化报表", "驾驶舱、画像、检索、导出", "FR-18 — FR-21", "4"]]
    b.append(table(LEFT, 300, ["模块", "职责", "需求编号", "条数"], rows,
                   [300, 440, 250, 146], 22, 56, align={3: "end"}))
    b.append(T(LEFT, 636, "21 条中必做 18 条、可选 3 条；每条需求在追踪矩阵中对应一个痛点与一个验收项。", 22, INK))
    return page(8, "21 条功能需求，分布于五个模块", "".join(b),
                "来源：说明书 5.2—5.6 功能需求表与表 5-7 追踪矩阵",
                lead="需求编号连续、粒度一致：一条需求对应一个可演示的动作。")


def p09():
    b = []
    roles = [("质量管理员", "做出判断：查看画像、处置预警、调整权重"),
             ("数据分析师", "开展实验：导入数据、执行挖掘、查看指标"),
             ("定时任务", "批量作业：夜间扫描、重算指数")]
    for i, (r, d) in enumerate(roles):
        y = 320 + i * 92
        b.append(T(LEFT, y, r, 26, BRAND, bold=True, family=HEI))
        b.append(T(300, y, d, 22, INK))
        b.append(L(LEFT, y + 30, 740, y + 30, DIV))
    b.append(label(800, 292, "11 个用例"))
    uc = ["导入与接入数据", "执行挖掘分析", "配置质量指标", "查看商品画像", "查看质量驾驶舱",
          "预警生成与分级", "预警处置", "配置预警规则", "报表导出", "基础数据管理", "任务调度监控"]
    for i, u in enumerate(uc):
        b.append(T(800, 330 + i * 26, "· " + u, 16, GRAY))
    b.append(T(LEFT, 636, "系统不承担无人值守的自动决策：预警由人确认或忽略，权重由人调整。", 22, INK))
    return page(9, "三类使用者，十一个用例", "".join(b),
                "来源：说明书 2.2 用户特点与 4.3 角色与用例")


def p10():
    b = []
    layers = [("展示层", ["质量驾驶舱", "商品画像", "预警处置", "报表导出"], "Vue 3 + Element Plus + ECharts"),
              ("服务层", ["认证与权限", "评论服务", "指数服务", "预警服务"], "Spring Boot 3 + Spring JDBC"),
              ("算法层", ["文本预处理", "情感分析", "方面识别", "刷评规则"], "FastAPI + scikit-learn"),
              ("数据层", ["MySQL 业务库", "分析结果", "指标与预警", "模型文件"], "MySQL 8 ／ 数据卷")]
    for i, (name, items, tech) in enumerate(layers):
        y = 232 + i * 90
        b.append(R(LEFT, y, 118, 70, PALE))
        b.append(T(LEFT + 20, y + 44, name, 22, INK, bold=True, family=HEI))
        for j, it in enumerate(items):
            b.append(T(226 + j * 164, y + 44, it, 22, INK))
        b.append(T(RIGHT, y + 44, tech, 16, GRAY, "end"))
        b.append(L(LEFT, y + 78, RIGHT, y + 78, DIV))
    b.append(band(596, "算法单独成进程：更换模型无需重启业务，业务发版亦无需重训模型。"))
    return page(10, "四层架构，算法独立进程", "".join(b),
                "来源：说明书 3.1 技术可行性与 8.3 算法服务接口",
                lead="分层的判据是变更频率：越靠下越稳定，越靠上越常改。")


def p11():
    b = []
    for name, x in [("P1 采集与治理", 72), ("P2 挖掘分析", 500), ("P3 指数与预警", 928)]:
        b.append(R(x, 236, 200, 84, "none", BRAND, 1.5))
        b.append(T(x + 100, 286, name, 22, INK, "middle", bold=True, family=HEI))
    for x in (72, 500, 928):
        b.append(L(x + 202, 278, x + 222, 278, BRAND, 1.5))
        b.append(TRI(x + 230, 278, "right", 5))
    for name, x in [("D1 评论库", 72), ("D2 分析结果库", 500), ("D3 指标预警库", 928)]:
        b.append(R(x, 470, 200, 64, "none", GRAY, 1))
        b.append(T(x + 100, 510, name, 22, INK, "middle"))
        b.append(L(x + 100, 322, x + 100, 462, GRAY, 1, "5 4"))
        b.append(TRI(x + 100, 464, "down", 5, GRAY))
        b.append(T(x + 110, 420, "读写", 16, GRAY))
    b.append(stack(LEFT, 562, ["过程之间只传递结构化数据；每个存储只由一个过程写入，跨存储读取须经过程转发。",
                               "外部实体仅两个：评论数据源提供原文，质量管理员下达处置并接收报告。",
                               "这两条约束是“数字可复现”的前提。"], 1080, 22, 34, 10, INK, 650))
    return page(11, "三个过程，三个存储", "".join(b),
                "来源：说明书 7.3 数据流（图 7-1）")


def p12():
    b = []
    chain = [("商品", "product", 72), ("评论", "review", 330), ("分析结果", "review_analysis", 588),
             ("质量指数", "quality_index", 846)]
    for name, tbl, x in chain:
        b.append(R(x, 232, 200, 84, "none", BRAND if x > 800 else GRAY, 1.5))
        b.append(T(x + 100, 270, name, 22, INK, "middle", bold=True, family=HEI))
        b.append(T(x + 100, 298, tbl, 16, GRAY, "middle"))
        if x < 846:
            b.append(L(x + 202, 274, x + 246, 274, DIV, 1.5))
            b.append(TRI(x + 254, 274, "right", 5, GRAY))
            b.append(T(x + 224, 258, "1 : N", 16, GRAY, "middle"))
    b.append(h2(LEFT, 380, "11 张表"))
    b.append(stack(LEFT, 420, ["主数据 4 张：商品、品类、供应商、用户",
                               "评论与分析 3 张：评论、分析、方面明细",
                               "指标与闭环 4 张：指数、预警、处置记录"],
                   470, 22, 34, 12, INK, 610))
    b.append(h2(600, 380, "指数为何携带参数版本"))
    b.append(stack(600, 420, ["权重、半衰期或收缩强度一改，历史指数即不可比。",
                              "param_version 落在每行，旧版本随时可查。",
                              "否则“这一分数如何得出”便无从回答。"], 604, 22, 34, 14, INK, 600))
    return page(12, "十一张表，三个核心实体", "".join(b),
                "来源：说明书 7.4 数据字典与 7.5 实体关系（图 7-2）")


def p13():
    b = []
    b.append(label(LEFT, 276, "性能（6 条 · 列关键 4 条）"))
    perf = [["NFR-01", "商品画像首屏", "P95 ≤ 3 s", "22 ms"],
            ["NFR-02", "驾驶舱首屏", "P95 ≤ 2 s", "9 ms"],
            ["NFR-03", "指数批算 10 万条", "≤ 5 min", "372 s"],
            ["NFR-04", "评论导入", "≥ 2 000 条/秒", "1 640 条/秒"]]
    b.append(table(LEFT, 300, ["编号", "指标", "目标", "实测"], perf, [92, 232, 196, 116], 22, 46,
                   align={2: "end", 3: "end"}))
    b.append(label(776, 276, "算法（4 条）"))
    alg = [["NFR-07", "情感 F1（二分类）", "≥ 0.85", "0.943"],
           ["NFR-08", "方面精确率", "≥ 0.85", "0.721"],
           ["NFR-09", "方面召回率", "≥ 0.65", "0.720"],
           ["NFR-10", "方面情感准确率", "≥ 0.75", "0.608"]]
    b.append(table(776, 300, ["编号", "指标", "目标", "实测"], alg, [86, 176, 92, 76], 22, 46,
                   align={2: "end", 3: "end"}))
    b.append(band(552, ["每项指标均注明测量条件：机器配置、数据量、并发数与取值口径。",
                        "未注明条件的指标，不构成可验收的指标。"]))
    return page(13, "每一项非功能指标都写明测量条件", "".join(b),
                "来源：说明书表 6-1 与表 6-2")


def p14():
    b = []
    cols = [("训练集", "online_shopping_10_cats", "训练二分类情感模型", "6.3 万条 · 十个品类",
             "cat·label·review",
             "二分类：0 负 / 1 正|去重后 61,573 条训练、1,000 条留出"),
            ("演示集", "yf_amazon", "支撑质量指数全链路", "720 万条 · 52 万商品",
             "productId·comment·rating·timestamp|逐字段说明见下页",
             "无人工标签；系统产出 sentiment、aspects_json、fake_prob"),
            ("对照集", "ChnSentiCorp", "跨域泛化对照，不参与训练", "7,000 余条 · 酒店语料",
             "label·text",
             "二分类；删去重合正文后余 2,192 条")]
    for i, (tag, name, use, scale, fields, labels) in enumerate(cols):
        x = LEFT + i * 380
        b.append(label(x, 258, tag, BRAND))
        b.append(T(x, 292, name, 22, INK, bold=True, family=HEI))
        b.append(T(x, 322, scale, 16, GRAY))
        b.append(para(x, 356, use, 340, 22, 34, INK, 390))
        b.append(L(x, 380, x + 340, 380, DIV))
        b.append(T(x, 410, "字段", 16, BRAND))
        b.append(para(x, 436, fields, 340, 16, 26, INK, 500))
        b.append(T(x, 520, "标签", 16, BRAND))
        b.append(para(x, 546, labels, 340, 16, 26, INK, 600))
    b.append(band(612, "评测标签另立一套：300 条金标含 410 个方面，31 特性归六维；3,000 条弱标注只训练方面模型。"))
    return page(14, "三套数据，各司其职", "".join(b),
                "来源：说明书表 7-1；scripts/build_dataset.py；data/eval/aspects.jsonl")


def p15():
    """字段字典：每个字段装什么、从哪来。"""
    b = []
    b.append(T(LEFT, 290, "字段", 16, GRAY))
    b.append(T(300, 290, "取值与含义", 16, GRAY))
    b.append(T(800, 290, "来源", 16, GRAY))
    b.append(L(LEFT, 302, RIGHT, 302, DIV))

    b.append(label(LEFT, 326, "源表 · 4 列（ratings.csv，降采样后入库）"))
    raw = [("productId", "商品编号，映射为 product_id；在监 1,120 个", "源表 ratings.csv"),
           ("comment", "正文，去重并截断至 2,000 字", "源表 → content_raw"),
           ("rating", "1–5 星整数；不作标签，仅与文本比对", "源表 → rating"),
           ("timestamp", "秒级时间戳，换算为 review_time", "源表，用于时间衰减")]
    for i, (f, val, src) in enumerate(raw):
        y = 354 + i * 40
        b.append(T(LEFT, y, f, 17, BRAND))
        b.append(T(300, y, val, 17, INK))
        b.append(T(800, y, src, 16, GRAY))
        b.append(L(LEFT, y + 14, RIGHT, y + 14, DIV))

    b.append(label(LEFT, 518, "派生 · 3 列（review_analysis 表，一条评论一行）", ACC))
    derived = [("sentiment", "极性 −1 负 / 0 中 / 1 正，另存 confidence",
                "情感分类  TF-IDF + 线性 SVM"),
               ("aspects_json", "六维 31 特性，含 polarity 与 strength（−1…1）",
                "31 特性词表 + 弱监督分类器"),
               ("fake_prob", "0–1 风险分，命中明细写入 fake_reason",
                "五条刷评规则加权，封顶 1")]
    for i, (f, val, src) in enumerate(derived):
        y = 546 + i * 40
        b.append(T(LEFT, y, f, 17, ACC))
        b.append(T(300, y, val, 17, INK))
        b.append(T(800, y, src, 16, GRAY))
        b.append(L(LEFT, y + 14, RIGHT, y + 14, DIV))
    return page(15, "三个字段是算出来的", "".join(b),
                "来源：db/schema.sql（review / review_analysis）；algo/core/sentiment.py、aspect.py、fake_rules.py",
                lead="源表四列只回答“谁、何时、说了什么”。|"
                     "sentiment、aspects_json、fake_prob 由分析管线算出，另表存放，不是源表原值。")


def p16():
    b = []
    rows = [("直接平移", "12 年跨度原样保留，近 7 天几乎无数据", "不可用", ACC),
            ("线性压缩至 400 天", "八成评论挤入两个月，月度曲线呈台阶", "不可用", ACC),
            ("加权分位归一化", "13 个月逐月递增，近 90 天样本充足", "采用", BRAND)]
    b.append(label(LEFT, 268, "三种时间对齐方案与判定"))
    for i, (name, note, verdict, col) in enumerate(rows):
        y = 318 + i * 86
        b.append(T(LEFT, y, name, 24, INK, bold=(i == 2), family=HEI))
        b.append(para(LEFT + 300, y, note, 620, 22, 34, GRAY, y + 40))
        b.append(T(RIGHT, y, verdict, 22, col, "end"))
        b.append(L(LEFT, y + 34, RIGHT, y + 34, DIV))
    b.append(para(LEFT, 596, "归一化只改变绝对时间与月间隔，不改变同月内的先后顺序；权重表与锚点位于数据管理页。", 1100, 22, 34, INK, 640))
    return page(16, "直接平移会保留十二年跨度", "".join(b),
                "来源：说明书 7.1；scripts/build_dataset.py")


def p17():
    b = []
    rows = [["回答的问题", "提到了哪个维度、哪个特性", "这句话是好评还是差评"],
            ["训练数据", "yf_amazon 评论 + 3,000 条弱标注", "online_shopping_10_cats，6.3 万条"],
            ["方法", "词表 ∪ 弱监督 LR，31 个二分类器", "TF-IDF + LinearSVC + 概率校准"],
            ["输出", "31 个特性码（0 / 1）", "极性 −1 / 0 / +1 与置信度"],
            ["指标", "特性级 F1 0.685（P 0.654 / R 0.720）", "二分类宏 F1 0.943"],
            ["落到字段", "aspects_json", "sentiment"],
            ["实际用途", "定 31 特性与六维归属，进指数", "判评论正负，供差评率与星级背离"]]
    b.append(table(LEFT, 260, [" ", "方面识别模型", "情感分类模型"], rows,
                   [170, 500, 466], 22, 40, 16))
    b.append(band(582, "方面定维度，情感定评论正负与可信度；强度由规则窗口给，指数里按样本权重汇合。"))
    return page(17, "两个模型：一个定维度，一个定极性", "".join(b),
                "来源：docs/测试报告.md「五种方案对比」「算法指标」；scripts/train.py",
                lead="同一条评论过两个模型：一个给维度、一个给正负；分工不同，下面逐项对照。")


def p18():
    b = []
    steps = [("① 维度得分", "s = Σ c_i·(1−p_i)·v_i ÷ Σ c_i·(1−p_i)",
              "v_i 为该评论在此维度的强度：窗口分与整句分按 0.65 / 0.35 融合后取 tanh 定幅、极性定号|"
              "同维度命中多个特性取均值；c_i = e^(−λΔt) 半衰期 90 天；p_i 为该评论刷评概率"),
             ("② 映射到 0—1", "S = (s + 1) ÷ 2",
              "把 −1…+1 的情感均值压入可比区间"),
             ("③ 贝叶斯收缩", "S′ = (n·S + m·p) ÷ (n + m)",
              "m 随样本量自适应：n 小则依先验，n 大则信数据"),
             ("④ 加权合成", "QI = 100 × Σ w_k · S′_k",
              "六维权重 0.28 / 0.12 / 0.15 / 0.13 / 0.17 / 0.15")]
    for i, (h, formula, note) in enumerate(steps):
        y = 244 + i * 96
        b.append(T(LEFT, y, h, 22, BRAND, bold=True, family=HEI))
        b.append(T(268, y, formula, 26, INK, family=SERIF))
        b.append(para(268, y + 28, note, 900, 16, 26, GRAY, y + (84 if i == 0 else 48)))
        b.append(L(LEFT, y + (76 if i == 0 else 46), RIGHT, y + (76 if i == 0 else 46), DIV))
    b.append(band(596, "附录 A 给出可手算的算例：同一组输入，手算与系统结果均为 68.5。"))
    return page(18, "四个步骤，得到一个 0—100 的分数", "".join(b),
                "来源：说明书 5.5 与附录 A；algo/core/qi.py")


def p19():
    b = []
    # 左：两条主因（口径）+ 两条背景（覆盖率与流程）
    b.append(T(LEFT, 268, "① 根因 · 指标口径（主）", 16, BRAND))
    b.append(para(LEFT, 292, "零强度计入：命中的方面里 18.0%|强度为 0，却被当中性拉向 0.5", 398, 16, 26, INK, 344))
    b.append(para(LEFT, 350, "收缩过强：m=30、先验 0.55，单维样本|n 常十几到几十，先验权重过半，全员齐亮", 398, 16, 26, INK, 402))
    b.append(para(LEFT, 408, "可复核：m 30→10，p90−p10 5.2 → 11.4", 398, 16, 26, BRAND, 434))
    b.append(T(LEFT, 444, "② 背景与流程（非主因）", 16, BRAND))
    b.append(para(LEFT, 468, "20.4% 评论无任何方面命中——证据更稀，|不足以把 1,120 个商品压到 55—59", 398, 16, 26, INK, 520))
    b.append(para(LEFT, 524, "预计算中断：analysis 仅 22%，剧本 3、5 漏标", 398, 16, 26, INK, 550))
    # 右：六项改动
    b.append(T(500, 268, "③ 六项改动（三轮）", 16, BRAND))
    for cx, w, head in [(500, 290, "改动"), (810, 210, "位置"), (1040, 168, "依据")]:
        b.append(T(cx, 300, head, 16, GRAY))
    b.append(L(500, 312, RIGHT, 312, DIV))
    rows = [("0 强度不计入维度样本", "qi.py", "“没提到”≠“中性”"),
            ("收缩 m 30→10，再改自适应", "qi.py · Bootstrap.java", "p90−p10 5.2 → 11.4"),
            ("强度两档改连续 tanh", "sentiment.py · aspect.py", "消掉 ±0.65 台阶"),
            ("R1 阈值按分布重标", "Bootstrap.java", "60/70 → 59.4/61.2"),
            ("R3 加门槛 · R4 近七日窗", "AlertService.java", "小样本变化无意义"),
            ("补齐预计算后重算", "scripts/precompute.py", "28,193 → 125,720 条")]
    for i, (a, loc, why) in enumerate(rows):
        y = 344 + i * 36
        b.append(T(500, y, a, 16, INK))
        b.append(T(810, y, loc, 16, GRAY, family=SERIF))
        b.append(T(1040, y, why, 16, GRAY))
        b.append(L(500, y + 10, RIGHT, y + 10, DIV))
    b.append(band(556, ["1,118 → 241 → 325 → 223 → 349：指标修复／召回提升／阈值重标／补齐预计算。",
                        "红色 1,055 → 130（11.6%）；橙 165、黄 54；剧本 S-01—S-05 全部标红。"]))
    return page(19, "把 99.8% 的预警压回 31.2%", "".join(b),
                "来源：docs/测试报告.md「指标区分度修复」与「连续强度 + 自适应收缩」；algo/core/qi.py",
                lead="不是数据脏：零值被当中性、收缩把分数拉回先验；先改口径，再重标阈值，最后补预计算。")


def p20():
    b = []
    total, x = 410, LEFT
    for name, v, color in [("有词面证据", 187, BRAND), ("可救", 49, BLUE), ("只能靠模型", 174, ACC)]:
        w = 1136 * v / total
        b.append(R(x, 282, w, 56, color))
        b.append(T(x + w / 2, 318, str(v), 22, "#FFFFFF", "middle"))
        x += w
    b.append(label(LEFT, 266, "410 个金标方面的构成"))
    labels = [("A 类 49 个", "同维度有词，但被归到其他特性——扩充词表可救"),
              ("B 类 174 个", "整条评论没有任何该维度线索——只有模型能救"),
              ("可达上限", "187 ÷ 410 = 0.456；补全 A 类也只到 0.576")]
    for i, (h, d) in enumerate(labels):
        y = 396 + i * 72
        b.append(T(LEFT, y, h, 22, INK, bold=True, family=HEI))
        b.append(T(264, y, d, 22, GRAY))
    b.append(band(606, "结论：召回偏低并非调参问题，而是 78% 的无证据方面超出词表能力。"))
    return page(20, "词表方案的召回上限为 45.6%", "".join(b),
                "来源：scripts/_ceiling_detail.py；300 条金标共 410 个方面")


def p21():
    b = []
    rows = [("① 纯词表（上线基线）", 0.557, "P 0.721 / R 0.454", GRAY),
            ("② 300 条 × 5 折 LR", 0.589, "P 0.491 / R 0.737，精确率下降", GRAY),
            ("③ 词表伪标签扩充", 0.568, "模型仅学会复现词表", GRAY),
            ("④ BERT 多标签", 0.449, "300 条训 1.1 亿参数，过拟合", ACC),
            ("⑤ LLM 弱标注 + LR", 0.685, "P 0.654 / R 0.720，召回达标", BRAND)]
    for i, (name, f1, note, color) in enumerate(rows):
        y = 306 + i * 60
        b.append(T(LEFT, y, name, 22, INK, bold=(i == 4), family=HEI))
        b.append(R(420, y - 18, 470, 20, PALE))
        b.append(R(420, y - 18, int(470 * f1 / 0.75), 20, color))
        b.append(T(920, y, "%.3f" % f1, 22, color, family=SERIF))
        b.append(T(RIGHT, y, note, 16, GRAY, "end"))
    b.append(L(420, 592, RIGHT, 592, DIV))
    b.append(T(LEFT, 630, "最终上线“词表 ∪ 弱监督模型”：3,000 条弱标注约 2 元，召回由 0.454 提升至 0.720。", 22, INK))
    return page(21, "方面识别：五种方案，一种上线", "".join(b),
                "来源：docs/测试报告.md「五种方案对比」；scripts/train_aspect_llm.py",
                lead="评测按方面实例计：预测与金标同码记 TP、多报记 FP、漏报记 FN，300 条统一累加。|这是多标签集合匹配，没有“正确预测为负”的位置，也就没有 TN。")


def p22():
    b = []
    b.append(T(LEFT, 280, "二分类（验收口径）", 22, BRAND, bold=True, family=HEI))
    cells = [("真正 475", 0, 0), ("漏报 31", 1, 0), ("误报 26", 0, 1), ("真负 468", 1, 1)]
    for lab, cx, cy in cells:
        x, y = LEFT + cx * 142, 316 + cy * 78
        b.append(R(x, y, 138, 74, PALE))
        b.append(T(x + 69, y + 46, lab, 22, INK, "middle"))
    b.append(T(LEFT, 512, "macro-F1 0.943　准确率 0.943", 26, INK, family=SERIF))
    b.append(para(LEFT, 546, "TF-IDF + LinearSVC + 概率校准；61,573 条训练、1,000 条留出", 520, 16, 26, GRAY, 600))
    b.append(L(640, 262, 640, 600, DIV))
    b.append(T(688, 280, "三分类（不作宣称）", 22, ACC, bold=True, family=HEI))
    b.append(para(688, 324, "产品仍输出好、中、差三档，因为平台本身设有中评，且差评率统计需将中评排除在外。", 510, 22, 34, INK, 400))
    b.append(para(688, 424, "但公开语料只有正负标签，没有中性金标；把缺失的中性类按 0 计入宏平均会得到 0.629，该数字既不可复现，也不反映模型能力。", 510, 22, 34, INK, 540))
    b.append(T(688, 580, "处理：如实呈现三档输出，验收只认二分类。", 22, BRAND))
    return page(22, "情感分类：二分类 0.943，三分类不作宣称", "".join(b),
                "来源：docs/metrics.json；scripts/evaluate.py")


def p23():
    b = []
    rows = [["R1", "综合指数跌破阈值", "— ／ 61.2 ／ 59.4", "低于", "自然月"],
            ["R2", "任一维度得分偏低", "— ／ 0.50 ／ 0.45", "低于", "自然月"],
            ["R3", "七日内差评率环比突增", "30% ／ 50% ／ 100%", "高于", "日滚动"],
            ["R4", "近七日疑似刷评占比", "35% ／ 50% ／ 65%", "高于", "日滚动"],
            ["R5", "相邻周期维度最大跌幅", "0.2 ／ 0.3 ／ 0.5", "高于", "自然月 · 环比"]]
    b.append(table(LEFT, 286, ["规则", "触发条件", "黄 ／ 橙 ／ 红", "方向", "时间轴"], rows,
                   [90, 370, 240, 90, 230], 22, 40))
    b.append(band(528, ["两条时间轴：自然月看月末出分；日滚动以最新一期指数的期终日期为终点，近 7 天对前 28 天。",
                        "R1／R2 只有红橙两级；命中多条只生成一条 MULTI，取最高级，7 天内只升级不重复。",
                        "扫描改为全量重算后，连跑两次同为 349 条——幂等是数字可信的前提。"]))
    return page(23, "五条规则，红橙黄三级", "".join(b),
                "来源：说明书 5.4；backend AlertService.java")


def p24():
    b = []
    b.append(R(LEFT, 320, 220, 64, "none", BRAND, 1.5))
    b.append(T(LEFT + 110, 360, "待处置", 22, INK, "middle"))
    b.append(T(LEFT, 412, "处置人 · 时间 · 意见", 16, GRAY))
    targets = [("已确认", "真问题，转人工跟进", 200),
               ("已忽略", "误报，须写明理由", 300),
               ("标记已处理", "已核实，留痕备查", 400)]
    for name, desc, ty in targets:
        b.append(R(432, ty, 300, 62, "none", GRAY, 1))
        b.append(T(452, ty + 28, name, 22, INK, bold=True, family=HEI))
        b.append(T(452, ty + 50, desc, 16, GRAY))
        b.append(L(294, 352, 428, ty + 31, DIV, 1.5))
        b.append(TRI(432, ty + 31, "right", 5))
    b.append(stack(LEFT, 500, ["每条预警均需人工签署处置意见：确认为真问题并转人工跟进，忽略须写明理由，已处理须留痕；处置记录连同操作日志保留 180 天，审计可查。",
                               "本期不做工单状态机与整改复评：两者取决于组织流程，超出课程可验证的范围。"],
                   1040, 22, 34, 12, INK, 600))
    b.append(band(604, "留痕的价值在于可追责：预警从不静默消失，每条都有处理人与处理时间。"))
    return page(24, "每条预警均由人工签署处置意见", "".join(b),
                "来源：说明书 5.4 FR-16/17；docs/测试报告.md")


def p25():
    b = []
    steps = [("① 测量", "dashboard P95 452.6 ms", "写脚本压测 200 次，取 P50 / P95 / P99"),
             ("② 定位", "相关子查询 174.8 ms", "每个商品一条 SELECT … LIMIT 1"),
             ("③ 改写", "窗口函数 30.1 ms", "ROW_NUMBER() 一次排出每个商品的最新一期"),
             ("④ 加索引", "覆盖索引 21.9 ms", "把统计所需列并入索引，免去回表"),
             ("⑤ 减次数", "计数合并 + 15 s 缓存", "四次 COUNT 合一，overview 短期缓存")]
    for i, (h, v, d) in enumerate(steps):
        y = 256 + i * 74
        b.append(T(LEFT, y, h, 22, BRAND, bold=True, family=HEI))
        b.append(T(196, y, v, 22, INK, family=SERIF))
        b.append(T(560, y, d, 16, GRAY))
        b.append(L(LEFT, y + 22, RIGHT, y + 22, DIV))
    b.append(band(608, "最终 P95 8.6 ms（绕过缓存 40.8 ms），较初版快 52 倍；保留 refresh 旁路供对账。"))
    return page(25, "五次改动，耗时降至五十二分之一", "".join(b),
                "来源：docs/bench-mysql.json；docs/测试报告.md")


def shot_page(num, title, lead, img, img_w, img_h, annos, source):
    """界面页：左侧整幅截图（宽 700 上下），右侧编号注解。"""
    b = [IMG(img, LEFT, 232, img_w, img_h)]
    ax = LEFT + img_w + 40
    aw = RIGHT - ax
    for i, (head, desc) in enumerate(annos):
        y = 254 + i * 100
        b.append(T(ax, y, "%02d" % (i + 1), 16, BRAND, family=SERIF))
        b.append(T(ax + 34, y, head, 22, INK, bold=True, family=HEI))
        b.append(para(ax + 34, y + 30, desc, aw - 34, 16, 26, GRAY, y + 62))
    return page(num, title, "".join(b), source, lead=lead)


def p26():
    return shot_page(26, "挖掘任务页：一次任务，一份参数与结果",
                     "数据接入与挖掘参数在同一屏内闭环，任务提交后页面可继续操作。",
                     "../images/mining-crop.png", 720, 350,
                     [("数据接入", "左侧上传 CSV，必填字段与时间格式在页内校验，失败率超过阈值即整批回滚"),
                      ("任务参数", "分析范围、参数版本、统计周期三项共同决定一次任务的口径"),
                      ("参数落库", "参数版本随任务写入，结果可按版本追溯与重算"),
                      ("任务入口", "左侧导航常驻，驾驶舱、画像、挖掘、预警四页同构")],
                     "界面截图：评论挖掘（数据接入与任务创建）· 1440 × 700")


def p27():
    return shot_page(27, "商品画像：从指数一路追溯到原文",
                     "四个区块同屏：指数、雷达、情感分布与评论证据。",
                     "../images/profile-crop.png", 545, 417,
                     [("指数与等级", "S-01 教学剧本商品 6.9 分，等级“极差”"),
                      ("六维雷达", "实线为本商品，虚线为同品类均值，用于判断短板维度"),
                      ("情感分布", "正面 16.67%、负面 83.33%，与注入剧本的构造一致"),
                      ("评论证据", "差评关键词与按方面抽取的原文，支撑人工复核")],
                     "界面截图：商品画像（S-01 教学剧本商品）· 1440 × 1100")


def p28():
    return shot_page(28, "预警与处置：分级列表与处置入口",
                     "预警按级别、品类与状态筛选，每条预警在同一行内完成核查与处置。",
                     "../images/alerts-crop.png", 700, 388,
                     [("筛选条件", "状态、级别、品类三维筛选；当前 349 条待处置，共 18 页"),
                      ("级别色标", "红、橙、黄三色标记行首，与规则命中的级别一致"),
                      ("规则证据", "每一行可追溯到触发该预警的规则与数值"),
                      ("处置动作", "确认、忽略、标记已处理三种操作，均记录处置人与时间")],
                     "界面截图：预警与处置（分级列表）· 1214 × 673")


def p29():
    return shot_page(29, "驾驶舱：四个数字对应四个动作",
                     "四个数字各自对应一个动作：看范围、看水平、看分化、看处置压力。",
                     "../images/dashboard-live-crop.png", 720, 417,
                     [("在监 1,120", "口径为有评论、在售且样本不少于 20 条；808 件已出指数"),
                      ("平均 65.8", "取最新一期（2026-11-01）指数均值，较上期 +0.32"),
                      ("p10—p90 分位带", "阴影为分位区间、虚线为中位数；带宽说分化，中线说水平"),
                      ("待处置 349", "本周新增 349 条，占在监 31.2%，逾期 0 条；分级见第 28 页")],
                     "界面截图：质量驾驶舱 · 2026-11-29 实机（1440 × 834）")


def p30():
    b = []
    rows = [["AC-01", "数据导入与批次管理", "导入 10% 错误 CSV，逐条提示可撤销", "通过"],
            ["AC-02", "数据治理", "重复被标记、敏感信息脱敏", "通过"],
            ["AC-03", "基础数据维护", "新增商品外键校验生效", "通过"],
            ["AC-04", "评论挖掘", "1 000 条样本输出情感、方面、刷评", "通过"],
            ["AC-05", "刷评规则", "每次命中给出可读理由", "通过"],
            ["AC-06", "质量指数计算", "与手算一致（误差 ≤ 0.1）", "通过"],
            ["AC-07", "指数重算与版本", "新版本可查，旧版本保留", "通过"],
            ["AC-08", "预警生成与分级", "生成三级预警、抑制窗口不重复", "通过"],
            ["NFR-07", "情感宏平均 F1（二分类）", "≥ 0.85", "0.943 通过"],
            ["NFR-08/09", "方面精确率 / 召回率", "≥ 0.85 / ≥ 0.65", "0.721 / 0.720"],
            ["NFR-10", "方面情感准确率", "≥ 0.75", "0.608 未达"]]
    b.append(table(LEFT, 226, ["编号", "验收项", "通过标准", "实测"], rows,
                   [116, 322, 468, 230], 16, 32, accent_row=10))
    b.append(T(LEFT, 642, "另有两条：三分类 F1 因缺少中性金标判为“不适用”；性能与幂等性分别见第 25、35 页。", 16, GRAY))
    return page(30, "十一条验收项，八条达标", "".join(b),
                "来源：docs/测试报告.md 验收章节；说明书表 10-1")


def p31():
    b = []
    for name, x in [("① 制定规范", 72), ("② 双人标注", 318), ("③ 一致性检验", 564), ("④ 分歧仲裁", 810)]:
        b.append(R(x, 268, 190, 60, "none", GRAY, 1))
        b.append(T(x + 95, 306, name, 22, INK, "middle"))
    for x in (72, 318, 564):
        b.append(L(x + 194, 298, x + 222, 298, DIV, 1.5))
        b.append(TRI(x + 228, 298, "right", 5, GRAY))
    b.append(T(LEFT, 404, "Kappa 0.757", 56, BRAND, family=SERIF))
    b.append(para(396, 396, "首轮 0.698 未达 0.7 门槛，定位为标注粒度偏粗，重标后达标", 756, 22, 34, INK, 430))
    b.append(para(LEFT, 452, "300 条评论、410 个方面，其中 33 行双标，极性一致率 96.1%。", 1060, 22, 34, INK, 480))
    b.append(para(LEFT, 486, "分歧最大处在“中”的判定：客观陈述（如“全书 320 页”）是否应计入中性评价。", 1060, 22, 34, INK, 516))
    b.append(para(LEFT, 520, "规范 v2 给出五条规则与 10 个示例，示例全部取自尚未标注的 176—300 段。", 1060, 22, 34, INK, 550))
    b.append(band(590, "标注质量本身须可被检验，否则指标没有意义。"))
    return page(31, "双人标注一致性：Kappa 0.757", "".join(b),
                "来源：data/eval/annotation_quality.json；data/eval/标注规范v2.md")


def p32():
    b = []
    b.append(L(640, 258, 640, 536, DIV))
    b.append(T(LEFT, 284, "误报（fp）：词歧义", 22, ACC, bold=True, family=HEI))
    for i, (q, why) in enumerate([("“这本书很好看”", "“好看”被判为外观设计"),
                                  ("“值得一读”", "“值得”被判为性价比"),
                                  ("“质量不错”", "“质量”这一泛词命中多个维度")]):
        y = 340 + i * 76
        b.append(T(LEFT, y, q, 22, INK))
        b.append(T(LEFT, y + 26, why, 16, GRAY))
    b.append(T(688, 284, "漏报（fn）：表达迂回", 22, BLUE, bold=True, family=HEI))
    for i, (q, why) in enumerate([("“用了一周就充不进电”", "未出现“续航”词面"),
                                  ("“和图片不是一个东西”", "未出现“相符”类词"),
                                  ("“客服让我自己联系厂家”", "转述无态度，识别不到")]):
        y = 340 + i * 76
        b.append(T(688, y, q, 22, INK))
        b.append(T(688, y + 26, why, 16, GRAY))
    b.append(band(560, ["已处理：剔除“好看”“值得”等歧义词，补充“太贵”“值得买”等短语。",
                        "其余方面交由弱监督模型补足，本轮不再扩充词表。"]))
    return page(32, "误报源于词歧义，漏报源于表达迂回", "".join(b),
                "来源：scripts/_fp_examples.py；词表 v2：30 个特性、190 个同义词")


def p33():
    b = []
    rows = [["S-01", "指数跌破", "近 30 天注入集中差评", "R1", "R1 · R2 · R4"],
            ["S-02", "差评突增", "7 天内差评占比翻倍", "R3", "R1—R5 全中"],
            ["S-03", "时间聚集", "同一小时 120 条评论", "R4", "R4"],
            ["S-04", "评分背离", "五星文本写负面", "R3 / R4", "R1—R5 全中"],
            ["S-05", "文本模板化", "同一句式重复 240 条", "R4", "R4"]]
    b.append(table(LEFT, 284, ["剧本", "类型", "注入手法", "设计靶心", "实际命中"], rows,
                   [110, 180, 360, 160, 220], 22, 48))
    b.append(para(LEFT, 566, "设计靶心指该剧本要验证的规则；其余条目由注入量连带触发，系统合并为一条 MULTI，五组均为红色。", 1136, 16, 26, GRAY, 592))
    b.append(band(600, "五个剧本在每次重灌后重跑一遍，均由红色规则命中——这是演示可复现的直接证据。"))
    return page(33, "五组可复现的注入场景", "".join(b),
                "来源：docs/scenario_check.json（2026-12-02 重生成）；scripts/scenario_check.py")


def p34():
    b = []
    for name, desc, x, y in [("web", "Nginx + 构建产物", 470, 236), ("backend", "Spring Boot · 8080", 470, 330),
                             ("algo", "FastAPI · 8001", 300, 440), ("mysql", "MySQL 8 · 3306", 640, 440)]:
        b.append(R(x, y, 240, 70, "none", BRAND if name == "backend" else GRAY, 1.5))
        b.append(T(x + 120, y + 32, name, 22, INK, "middle", bold=True, family=HEI))
        b.append(T(x + 120, y + 58, desc, 16, GRAY, "middle"))
    b.append(L(590, 306, 590, 326, DIV, 1.5))
    b.append(TRI(590, 330, "down", 5))
    b.append(L(500, 400, 430, 436, DIV, 1.5))
    b.append(L(680, 400, 750, 436, DIV, 1.5))
    b.append(T(LEFT, 268, "一条命令起停", 22, BRAND, bold=True, family=HEI))
    b.append(P(LEFT, 300, ["docker compose up -d", "按健康检查顺序启动：", "mysql → algo → backend → web"], 16, GRAY, 26))
    b.append(T(940, 268, "三处国内网络本地化", 22, BRAND, bold=True, family=HEI))
    b.append(P(940, 300, ["Maven 镜像：一小时未完 → 97 s", "PyPI 镜像：26 KB/s → 225 KB/s", "镜像加速：拉取 node 130 MB 用 46 s"], 16, GRAY, 26))
    b.append(T(LEFT, 540, "分发包 678.6 MB（四镜像 OCI 去重后）＋ 9.1 MB 种子，可离线分发。", 16, GRAY))
    b.append(band(574, "组员按三步交接：docker load → 解压种子 → docker compose up -d。"))
    return page(34, "容器化部署：一条命令启动四容器", "".join(b),
                "来源：docker-compose.yml；docs/组员启动说明.md")


def p35():
    b = []
    rows = [["评论数", "125,720", "125,720"],
            ["商品数", "1,120", "1,120"],
            ["预警数", "349", "349"],
            ["平均 QI（全库）", "65.2", "65.2"],
            ["剧本命中", "5 / 5", "5 / 5"]]
    b.append(table(LEFT, 252, ["指标", "第一次 down -v 重灌", "第二次 down -v 重灌"], rows,
                   [240, 300, 300], 22, 46, align={1: "end", 2: "end"}))
    b.append(para(LEFT, 552, "关键改动：预警扫描由增量改为全量重算（循环前清表），结果与执行次数无关。", 1040, 22, 34, INK, 600))
    b.append(para(LEFT, 604, "镜像内代码同样可校验：解出 app.jar，在 class 中检索 59.4 与 DELETE FROM alert。", 1040, 16, 26, GRAY, 650))
    return page(35, "两次清库重灌，得到同一组数字", "".join(b),
                "来源：docs/测试报告.md；backend AlertService.java")


def p36():
    b = []
    quads = [("文档", ["说明书 33 页（29 表 9 图）", "实现方案 15 节", "测试报告含 5 组实验"], 72, 250),
             ("代码", ["backend / algo / web 三段", "103 个文件入库", "单元测试与接口测试"], 600, 250),
             ("数据", ["12.6 万条评论、1,120 个商品", "300 条金标、3,000 条弱标注", "种子 9.1 MB，可分发"], 72, 450),
             ("镜像", ["四容器 compose 编排", "镜像包 678.6 MB", "三步启动说明"], 600, 450)]
    for name, items, x, y in quads:
        b.append(h2(x, y, name))
        b.append(L(x, y + 12, x + 440, y + 12, DIV))
        for i, it in enumerate(items):
            b.append(T(x, y + 54 + i * 32, it, 22, INK))
    return page(36, "四类交付物：文档、代码、数据、镜像", "".join(b),
                "来源：仓库 README 与 docs/")


def p37():
    b = []
    b.append(T(LEFT, 280, "已达成", 22, BRAND, bold=True, family=HEI))
    for i, t in enumerate(["指数可用：区间 6.9—99.6，红色 11.6%，重灌幂等",
                           "方面可用：P 0.721 / R 0.720，召回首次达标",
                           "工程可用：P95 8.6 ms，一条命令起停"]):
        b.append(T(LEFT, 330 + i * 36, "· " + t, 22, INK))
    b.append(T(LEFT, 476, "尚存局限", 22, ACC, bold=True, family=HEI))
    for i, t in enumerate(["中性金标缺失：三分类只能报实测，不能验收",
                           "长尾方面仍有 174 个无线索，需人工标注扩到 1,500 条",
                           "单机部署，未做分库与高可用"]):
        b.append(T(LEFT, 526 + i * 36, "· " + t, 22, INK))
    b.append(L(640, 262, 640, 600, DIV))
    b.append(T(688, 280, "分工", 22, GRAY, bold=True, family=HEI))
    for i, t in enumerate(["陈俊羽　数据管道、指数与预警引擎、说明书",
                           "田一涵　方面识别、300 条金标、刷评规则",
                           "庞浩谦　情感模型、画像与检索接口",
                           "董理　前端三页、Docker 编排、性能优化"]):
        b.append(T(688, 326 + i * 34, t, 22, INK))
    b.append(T(688, 512, "谢谢，请评委提问。", 28, BRAND))
    return page(37, "证明了度量可行，也如实列出三处局限", "".join(b),
                "软件工程课程设计 · 2026 年 11 月")


PAGES = [
    ("01_cover.svg", p01), ("02_toc.svg", p02), ("03_three_problems.svg", p03),
    ("04_bi_gap.svg", p04), ("05_pipeline.svg", p05), ("06_scope.svg", p06),
    ("07_sources.svg", p07), ("08_modules.svg", p08), ("09_roles.svg", p09),
    ("10_architecture.svg", p10), ("11_dataflow.svg", p11), ("12_data_model.svg", p12),
    ("13_nfr.svg", p13), ("14_datasets.svg", p14), ("15_fields.svg", p15), ("16_timeline.svg", p16),
    ("17_two_models.svg", p17), ("18_formula.svg", p18), ("19_turning_point.svg", p19),
    ("20_ceiling.svg", p20), ("21_models.svg", p21), ("22_sentiment.svg", p22), ("23_alerts.svg", p23),
    ("24_disposal.svg", p24), ("25_performance.svg", p25), ("26_ui_mining.svg", p26),
    ("27_ui_profile.svg", p27), ("28_ui_alerts.svg", p28), ("29_ui_dashboard.svg", p29),
    ("30_acceptance.svg", p30), ("31_annotation.svg", p31), ("32_errors.svg", p32),
    ("33_scenarios.svg", p33), ("34_containers.svg", p34), ("35_reproducible.svg", p35),
    ("36_deliverables.svg", p36), ("37_closing.svg", p37),
]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    # 清掉旧命名，避免残留 32 页文件混入导出
    for fn in os.listdir(OUT):
        if fn.endswith(".svg"):
            os.remove(os.path.join(OUT, fn))
    for fn, f in PAGES:
        save(fn, f())
        print("  " + fn)
    print("共 %d 页" % len(PAGES))
    if _WARN:
        print("版式警告 %d 条：" % len(_WARN))
        for w in _WARN[:40]:
            print("  - " + w)
    else:
        print("版式自检：无越界、无半字断行")

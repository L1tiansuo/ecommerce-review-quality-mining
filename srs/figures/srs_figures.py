# -*- coding: utf-8 -*-
"""生成《软件需求分析规格说明书》所需的全部插图（Pillow 绘制）。"""
import os
import math
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = BASE
os.makedirs(OUT, exist_ok=True)

S = 2  # 超采样倍数
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"

NAVY = "#1F3864"
BLUE = "#2F5597"
LBLUE = "#DCE6F2"
FILL = "#EDF3FB"
ORANGE = "#C55A11"
OFILL = "#FBE5D6"
YELLOW = "#BF9000"
YFILL = "#FFF2CC"
GREEN = "#548235"
GFILL = "#E2EFDA"
GRAY = "#595959"
LGRAY = "#F2F2F2"
RED = "#C00000"


class Fig:
    def __init__(self, w, h, bg="#FFFFFF"):
        self.w, self.h = w, h
        self.img = Image.new("RGB", (w * S, h * S), bg)
        self.d = ImageDraw.Draw(self.img)
        self._fonts = {}

    def font(self, size, bold=False):
        key = (round(size, 1), bold)
        if key not in self._fonts:
            self._fonts[key] = ImageFont.truetype(FONT_BOLD if bold else FONT_REG, int(size * S))
        return self._fonts[key]

    def text(self, x, y, s, size=28, bold=False, fill="#111111", anchor="mm", align="center"):
        if not s:
            return
        self.d.multiline_text(
            (x * S, y * S), s, font=self.font(size, bold), fill=fill,
            anchor=anchor, align=align, spacing=int(size * S * 0.42),
        )

    def box(self, x, y, w, h, s="", fill=FILL, edge=BLUE, size=28, bold=False,
            radius=10, lw=2, color="#111111"):
        self.d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], radius=radius * S,
                                 fill=fill, outline=edge, width=int(lw * S))
        if s:
            self.text(x + w / 2, y + h / 2, s, size, bold, color)

    def diamond(self, cx, cy, w, h, s, size=24, fill=YFILL, edge=YELLOW, lw=2):
        pts = [(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]
        self.d.polygon([(p[0] * S, p[1] * S) for p in pts], fill=fill, outline=edge, width=int(lw * S))
        self.text(cx, cy, s, size)

    def ellipse(self, cx, cy, rx, ry, s="", size=24, fill=YFILL, edge=YELLOW, lw=2, color="#111111"):
        self.d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S],
                       fill=fill, outline=edge, width=int(lw * S))
        if s:
            self.text(cx, cy, s, size, False, color)

    def line(self, pts, color="#404040", lw=2, dash=False, dash_len=10, gap=8):
        if dash:
            for i in range(len(pts) - 1):
                x1, y1 = pts[i]
                x2, y2 = pts[i + 1]
                dist = math.hypot(x2 - x1, y2 - y1)
                if dist == 0:
                    continue
                ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
                d = 0.0
                while d < dist:
                    e = min(d + dash_len, dist)
                    self.d.line([((x1 + ux * d) * S, (y1 + uy * d) * S),
                                 ((x1 + ux * e) * S, (y1 + uy * e) * S)],
                                fill=color, width=int(lw * S))
                    d = e + gap
        else:
            self.d.line([(p[0] * S, p[1] * S) for p in pts], fill=color, width=int(lw * S), joint="curve")

    def _head(self, p1, p2, color, size=12):
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        L = size * 1.9
        W = size * 0.85
        tip = (p2[0], p2[1])
        a = (tip[0] - L * math.cos(ang) + W * math.sin(ang), tip[1] - L * math.sin(ang) - W * math.cos(ang))
        b = (tip[0] - L * math.cos(ang) - W * math.sin(ang), tip[1] - L * math.sin(ang) + W * math.cos(ang))
        self.d.polygon([(tip[0] * S, tip[1] * S), (a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=color)

    def arrow(self, pts, color="#404040", lw=2, head=12, both=False, dash=False):
        self.line(pts, color, lw, dash)
        if len(pts) >= 2:
            self._head(pts[-2], pts[-1], color, head)
            if both:
                self._head(pts[1], pts[0], color, head)

    def actor(self, cx, cy, label, size=1.0):
        r = 11 * size
        self.d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
                       outline="#333333", width=int(2 * S))
        self.line([(cx, cy + r), (cx, cy + 42 * size)], color="#333333", lw=2)
        self.line([(cx - 26 * size, cy + 20 * size), (cx + 26 * size, cy + 20 * size)], color="#333333", lw=2)
        self.line([(cx, cy + 42 * size), (cx - 20 * size, cy + 74 * size)], color="#333333", lw=2)
        self.line([(cx, cy + 42 * size), (cx + 20 * size, cy + 74 * size)], color="#333333", lw=2)
        if label:
            self.text(cx, cy + 96 * size, label, 26)

    def save(self, name):
        path = os.path.join(OUT, name)
        self.img.resize((self.w, self.h), Image.LANCZOS).save(path, dpi=(300, 300))
        print("saved", name, self.w, self.h)
        return path


# ---------------------------------------------------------------- 图2-1 总体架构
def fig_arch():
    f = Fig(1600, 880)
    labels = ["展示层", "服务层", "算法层", "数据层", "采集层"]
    ys = [30, 164, 298, 432, 566]
    bands = [
        ["质量驾驶舱", "商品质量分析", "预警与工单", "报表中心"],
        ["认证与权限", "商品评论服务", "质量指数服务", "预警服务", "工单服务", "报表导出"],
        ["文本预处理", "情感分析", "方面级情感", "主题与关键词", "虚假评论识别"],
        ["MySQL\n业务库", "Redis\n缓存", "对象存储", "数据集与文件"],
        ["公开数据集导入", "CSV / Excel\n导入", "商品与订单数据", "合规采集\n（可选）"],
    ]
    for i, (lab, items) in enumerate(zip(labels, bands)):
        y = ys[i]
        f.box(40, y, 110, 118, lab, fill=NAVY, edge=NAVY, size=28, bold=True, color="#FFFFFF")
        n = len(items)
        gap = 10
        w = (1395 - gap * (n - 1)) / n
        for j, it in enumerate(items):
            f.box(165 + j * (w + gap), y, w, 118, it, size=26)

    f.box(40, 710, 1520, 120, "", fill=LGRAY, edge="#BFBFBF")
    f.text(110, 770, "支撑层", 26, True, "#404040")
    sup = ["RBAC 权限模型", "操作日志审计", "任务调度", "容器化部署", "监控与告警"]
    w = (1330 - 10 * 4) / 5
    for j, it in enumerate(sup):
        f.box(185 + j * (w + 10), 728, w, 84, it, fill="#FFFFFF", edge="#BFBFBF", size=24)
    return f.save("fig2_1_arch.png")


# ---------------------------------------------------------------- 图4-1 业务流程
def fig_flow():
    f = Fig(1600, 880)
    top = ["① 多源评论接入", "② 清洗·去重·脱敏", "③ 挖掘与情感计算", "④ 质量指数计算"]
    xs = [50, 435, 820, 1205]
    for x, t in zip(xs, top):
        f.box(x, 70, 345, 100, t, size=28, bold=True)
    for i in range(3):
        f.arrow([(xs[i] + 345, 120), (xs[i + 1] - 4, 120)], color="#7F7F7F", head=10)

    nodes = [
        ("预警判定与分级", 800, 340),
        ("生成并派发工单", 1130, 540),
        ("商家整改落实", 800, 740),
        ("复核与复评", 470, 540),
    ]
    for t, cx, cy in nodes:
        f.box(cx - 160, cy - 52, 320, 104, t, size=28, bold=True, fill=GFILL, edge=GREEN)
    f.arrow([(960, 340), (1050, 490)], color=GREEN, head=11)
    f.arrow([(1130, 592), (960, 700)], color=GREEN, head=11)
    f.arrow([(640, 700), (510, 592)], color=GREEN, head=11)
    f.arrow([(470, 488), (640, 380)], color=GREEN, head=11)
    for txt, cx, cy in [("触发", 980, 400), ("派单", 1060, 640), ("整改", 550, 650), ("验证", 540, 420)]:
        f.text(cx, cy, txt, 22, fill=GREEN)

    f.text(800, 540, "PDCA\n质量改进闭环", 30, True, "#375623")
    f.text(800, 600, "Plan → Do → Check → Act", 22, False, "#548235")

    f.arrow([(1300, 170), (1300, 250), (1000, 250), (1000, 288)], color="#7F7F7F", head=10, dash=True)
    f.text(1150, 232, "指标结果驱动", 22, fill=GRAY)

    f.arrow([(310, 540), (25, 540), (25, 120), (46, 120)], color=ORANGE, head=10, dash=True)
    f.text(70, 330, "策略与权重调整", 22, fill=ORANGE, anchor="lm")
    return f.save("fig4_1_flow.png")


# ---------------------------------------------------------------- 图4-2 用例图
def fig_usecase():
    f = Fig(1600, 1120)
    f.box(330, 30, 920, 1040, "", fill="#FFFFFF", edge="#8EA9DB", lw=2, radius=6)
    f.text(790, 66, "电商商品评论数据挖掘与产品质量管理系统", 26, True, BLUE)

    actors = {
        "质量管理员": (200, 260),
        "商家": (200, 700),
        "数据分析师": (200, 920),
        "系统管理员": (1420, 560),
        "定时任务": (1420, 1000),
    }
    for name, (cx, cy) in actors.items():
        f.actor(cx, cy, name)

    ucs = [
        ("导入与接入数据", 520, 170), ("执行挖掘分析", 790, 170), ("配置质量指标", 1060, 170),
        ("查看商品质量画像", 520, 360), ("质量驾驶舱", 790, 360), ("预警生成与分级", 1060, 360),
        ("预警处置", 520, 550), ("工单管理", 790, 550), ("整改与复评", 1060, 550),
        ("报表导出", 520, 740), ("基础数据管理", 790, 740), ("用户与权限管理", 1060, 740),
        ("任务调度监控", 1060, 930),
    ]
    idx = {u[0]: (u[1], u[2]) for u in ucs}

    assoc = {
        "质量管理员": ["导入与接入数据", "执行挖掘分析", "查看商品质量画像", "质量驾驶舱", "预警处置", "报表导出"],
        "商家": ["查看商品质量画像", "工单管理", "整改与复评"],
        "数据分析师": ["执行挖掘分析", "质量驾驶舱", "报表导出"],
        "系统管理员": ["配置质量指标", "基础数据管理", "用户与权限管理"],
        "定时任务": ["预警生成与分级", "任务调度监控"],
    }
    for a, lst in assoc.items():
        ax, ay = actors[a]
        for u in lst:
            ux, uy = idx[u]
            if ax < 800:
                f.line([(ax + 34, ay), (ux - 122, uy)], color="#9E9E9E", lw=1.5)
            else:
                f.line([(ax - 34, ay), (ux + 122, uy)], color="#9E9E9E", lw=1.5)

    for name, cx, cy in ucs:
        f.ellipse(cx, cy, 122, 46, name, size=22, fill=YFILL, edge=YELLOW)
    return f.save("fig4_2_usecase.png")


# ---------------------------------------------------------------- 图5-1 功能结构
def fig_func():
    f = Fig(1600, 600)
    f.box(540, 22, 520, 72, "电商商品评论数据挖掘与产品质量管理系统",
          size=24, bold=True, fill=NAVY, edge=NAVY, color="#FFFFFF")
    rows = [
        [("M1 数据接入", 40), ("M2 数据治理", 430), ("M3 评论挖掘", 820), ("M4 质量指数", 1210)],
        [("M5 质量预警", 40), ("M6 质量闭环", 430), ("M7 可视化报表", 820), ("M8 系统管理", 1210)],
    ]
    f.line([(800, 94), (800, 144)], color="#404040", lw=2)
    f.line([(215, 144), (1385, 144)], color="#404040", lw=2)
    f.line([(800, 144), (800, 404)], color="#404040", lw=2)
    f.line([(215, 404), (1385, 404)], color="#404040", lw=2)
    for ri, row in enumerate(rows):
        y = 174 if ri == 0 else 434
        for name, x in row:
            f.line([(x + 175, 144 if ri == 0 else 404), (x + 175, y)], color="#404040", lw=2)
            f.box(x, y, 350, 96, name, size=28, bold=True)
    return f.save("fig5_1_func.png")


# ---------------------------------------------------------------- 图7-1 数据流图
def fig_dfd():
    f = Fig(1600, 700)

    def proc(x, y, code, name):
        f.box(x, y, 200, 100, "", fill="#FFFFFF", edge=BLUE, radius=8)
        f.text(x + 100, y + 32, code, 20, True, BLUE)
        f.text(x + 100, y + 68, name, 24, True)

    def store(x, y, code, name):
        f.d.rectangle([x * S, y * S, (x + 200) * S, (y + 80) * S], fill="#FFFFFF", outline="#404040", width=2 * S)
        f.line([(x + 52, y), (x + 52, y + 80)], color="#404040", lw=2)
        f.text(x + 26, y + 40, code, 20, True, "#404040")
        f.text(x + 126, y + 40, name, 22, True)

    f.box(40, 80, 170, 80, "评论数据源", size=24, fill="#FFFFFF", edge="#404040", radius=4)
    f.box(40, 290, 170, 80, "质量管理员", size=24, fill="#FFFFFF", edge="#404040", radius=4)
    f.box(40, 600, 170, 80, "商家", size=24, fill="#FFFFFF", edge="#404040", radius=4)

    proc(280, 70, "P1", "采集与治理")
    proc(610, 70, "P2", "挖掘分析")
    proc(940, 70, "P3", "指标与预警")

    store(280, 420, "D1", "评论库")
    store(610, 420, "D2", "分析结果库")
    store(940, 420, "D3", "指标/预警库")
    store(1250, 420, "D4", "工单库")

    f.arrow([(210, 120), (278, 120)], head=9)
    f.text(244, 100, "原始评论", 18, fill=GRAY)

    def plabel(x, y, t):
        f.text(x, y, t, 17, fill=GRAY)

    f.arrow([(480, 120), (608, 120)], head=9)
    plabel(544, 100, "结构化评论")
    f.arrow([(810, 120), (938, 120)], head=9)
    plabel(874, 100, "情感/方面结果")

    f.arrow([(380, 170), (380, 420)], head=9, both=True)
    f.text(392, 295, "读写评论", 18, fill=GRAY, anchor="lm")
    f.arrow([(710, 170), (710, 420)], head=9, both=True)
    f.text(722, 295, "读写分析结果", 18, fill=GRAY, anchor="lm")
    f.arrow([(1040, 170), (1040, 420)], head=9, both=True)
    f.text(1052, 295, "读写指标", 18, fill=GRAY, anchor="lm")

    f.arrow([(1140, 120), (1350, 120), (1350, 420)], head=9)
    f.text(1362, 270, "预警与工单记录", 18, fill=GRAY, anchor="lm")

    f.arrow([(1040, 500), (1040, 545), (125, 545), (125, 372)], head=9)
    f.text(620, 528, "质量报告 / 预警通知", 18, fill=GRAY)

    f.arrow([(1350, 500), (1350, 640), (214, 640)], head=9, both=True)
    f.text(780, 622, "整改任务 / 结果反馈", 18, fill=GRAY)
    return f.save("fig7_1_dfd.png")


# ---------------------------------------------------------------- 图7-2 ER
def fig_er():
    f = Fig(1600, 860)

    def ent(x, y, w, name, fields, edge=BLUE, fill=FILL):
        h = 44 + 34 * len(fields)
        f.box(x, y, w, h, "", fill=fill, edge=edge, radius=6)
        f.d.rectangle([x * S, y * S, (x + w) * S, (y + 44) * S], fill=edge)
        f.text(x + w / 2, y + 22, name, 24, True, "#FFFFFF")
        for i, fd in enumerate(fields):
            f.text(x + 14, y + 44 + 17 + 34 * i, fd, 22, anchor="lm", align="left")
        return (x, y, w, h)

    ent(50, 60, 200, "供应商", ["PK 供应商编号", "名称", "联系方式"], edge=NAVY)
    ent(350, 60, 240, "商品", ["PK 商品编号", "名称 / 品牌 / 品类", "FK 供应商编号"])
    ent(690, 60, 260, "评论", ["PK 评论编号", "FK 商品编号", "评分 / 内容 / 时间"], edge=GREEN)
    ent(1050, 60, 280, "分析结果", ["PK 结果编号", "FK 评论编号", "情感/方面/是否刷评"], edge=GREEN)
    ent(350, 380, 280, "质量指数", ["PK 指数编号", "FK 商品编号", "周期 / 得分 / 等级"], edge=ORANGE)
    ent(760, 380, 240, "预警", ["PK 预警编号", "FK 商品编号", "规则 / 级别 / 状态"], edge=ORANGE)
    ent(1100, 380, 240, "工单", ["PK 工单编号", "FK 预警编号", "负责人 / 期限 / 状态"], edge=ORANGE)
    ent(1100, 680, 240, "复评记录", ["PK 记录编号", "FK 工单编号", "复评得分 / 结论"], edge=GRAY)
    ent(50, 680, 200, "品类", ["PK 品类编号", "名称 / 上级品类"], edge=NAVY)

    def rel_h(x1, x2, y, name):
        f.line([(x1, y), (x2, y)], color="#7F7F7F", lw=2)
        f.text((x1 + x2) / 2, y - 22, name, 19, fill=GRAY)
        f.text(x1 + 16, y + 20, "1", 19, fill="#404040")
        f.text(x2 - 16, y + 20, "N", 19, fill="#404040")

    def rel_v(x, y1, y2, name):
        f.line([(x, y1), (x, y2)], color="#7F7F7F", lw=2)
        f.text(x + 18, (y1 + y2) / 2, name, 19, fill=GRAY, anchor="lm")
        f.text(x + 16, y1 + 18, "1", 19, fill="#404040")
        f.text(x + 16, y2 - 18, "N", 19, fill="#404040")

    rel_h(250, 350, 128, "供货")
    rel_h(590, 690, 128, "拥有")
    rel_h(950, 1050, 128, "产生")
    rel_v(470, 196, 380, "评价")
    rel_h(630, 760, 448, "触发")
    rel_h(1000, 1100, 448, "派生")
    rel_v(1220, 516, 680, "复评")

    # 品类 → 商品
    f.line([(150, 680), (150, 240), (420, 240), (420, 196)], color="#7F7F7F", lw=2)
    f.text(160, 660, "1", 19, fill="#404040", anchor="lm")
    f.text(430, 212, "N", 19, fill="#404040", anchor="lm")
    f.text(160, 250, "归类", 19, fill=GRAY, anchor="lm")
    return f.save("fig7_2_er.png")


# ---------------------------------------------------------------- 界面原型框架
def ui_frame(title):
    f = Fig(1600, 980)
    f.d.rectangle([0, 0, 1600 * S, 980 * S], fill="#FFFFFF")
    f.box(16, 16, 1568, 948, "", fill="#FFFFFF", edge="#BFBFBF", radius=8, lw=1.5)
    f.d.rectangle([16 * S, 16 * S, 1584 * S, 74 * S], fill="#F7F9FC")
    f.text(40, 45, title, 26, True, NAVY, anchor="lm")
    f.text(1522, 45, "质量管理员", 23, fill=GRAY, anchor="rm")
    f.d.polygon([(1534 * S, 40 * S), (1548 * S, 40 * S), (1541 * S, 50 * S)], fill=GRAY)
    f.d.rectangle([16 * S, 75 * S, 226 * S, 964 * S], fill="#F7F9FC")
    menu = ["质量驾驶舱", "商品质量分析", "评论挖掘", "预警中心", "整改工单", "报表中心", "系统管理"]
    for i, m in enumerate(menu):
        y = 110 + i * 52
        if i == 0:
            f.d.rectangle([16 * S, (y - 22) * S, 226 * S, (y + 22) * S], fill="#DCE6F2")
        f.text(126, y, m, 22, i == 0, NAVY if i == 0 else "#404040")
    return f


def fig_ui_dashboard():
    f = ui_frame("电商评论质量分析平台 / 质量驾驶舱")
    kpis = [("在监商品", "1,286", "较上周 +12"), ("平均质量指数", "82.4", "较上周 +1.8"),
            ("本周新增预警", "17", "红色 3 条"), ("待处理工单", "9", "超期 2 条")]
    for i, (k, v, s) in enumerate(kpis):
        x = 250 + i * 330
        f.box(x, 96, 300, 110, "", fill="#FFFFFF", edge="#DCE6F2", radius=8)
        f.text(x + 18, 128, k, 20, fill=GRAY, anchor="lm")
        f.text(x + 18, 168, v, 34, True, NAVY, anchor="lm")
        f.text(x + 200, 168, s, 18, fill="#548235", anchor="lm")

    f.box(250, 226, 1290, 280, "", fill="#FFFFFF", edge="#DCE6F2", radius=8)
    f.text(270, 252, "质量指数趋势（近 30 天）", 22, True, "#404040", anchor="lm")
    ox, oy, cw, ch = 300, 470, 1200, 160
    for i in range(5):
        y = oy - ch * i / 4
        f.line([(ox, y), (ox + cw, y)], color="#E7E6E6", lw=1)
        f.text(ox - 16, y, str(70 + i * 5), 18, fill="#808080", anchor="rm")
    pts = [(ox + cw * i / 29, oy - ch * (0.45 + 0.25 * math.sin(i / 4.0) + 0.18 * i / 29)) for i in range(30)]
    f.line(pts, color=BLUE, lw=3)
    pts2 = [(x, y + 26) for x, y in pts]
    f.line(pts2, color=ORANGE, lw=2, dash=True)
    for i in range(0, 30, 5):
        f.text(ox + cw * i / 29, oy + 24, "10-%02d" % (i + 1), 16, fill="#808080")
    f.text(1520, 250, "综合指数", 18, fill=BLUE, anchor="rm")
    f.text(1520, 274, "差评影响", 18, fill=ORANGE, anchor="rm")

    f.box(250, 526, 620, 300, "", fill="#FFFFFF", edge="#DCE6F2", radius=8)
    f.text(270, 552, "质量维度得分", 22, True, "#404040", anchor="lm")
    dims = [("商品质量", 0.86), ("外观设计", 0.78), ("物流配送", 0.71), ("客服服务", 0.69), ("性价比", 0.83)]
    for i, (d, v) in enumerate(dims):
        y = 600 + i * 44
        f.text(290, y, d, 19, fill="#404040", anchor="lm")
        f.d.rectangle([390 * S, (y - 11) * S, 800 * S, (y + 11) * S], fill="#EDF3FB")
        f.d.rectangle([390 * S, (y - 11) * S, (390 + 410 * v) * S, (y + 11) * S], fill=BLUE)
        f.text(825, y, "%.2f" % v, 19, fill=GRAY, anchor="lm")

    f.box(890, 526, 650, 300, "", fill="#FFFFFF", edge="#DCE6F2", radius=8)
    f.text(910, 552, "最新质量预警", 22, True, "#404040", anchor="lm")
    rows = [("红色", "P-2031 无线耳机", "差评率 7 日突增 62%"),
            ("橙色", "P-1187 保温杯", "方面“密封性”情感骤降"),
            ("黄色", "P-0862 运动鞋", "疑似刷评占比 31%"),
            ("橙色", "P-1744 充电宝", "质量指数跌破 70")]
    for i, (lv, name, desc) in enumerate(rows):
        y = 600 + i * 52
        col = {"红色": RED, "橙色": ORANGE, "黄色": YELLOW}[lv]
        f.box(910, y - 16, 46, 32, lv[0], fill=col, edge=col, size=20, color="#FFFFFF", radius=4)
        f.text(970, y, name, 19, fill="#262626", anchor="lm")
        f.text(1160, y, desc, 18, fill=GRAY, anchor="lm")
    return f.save("fig8_1_ui_dashboard.png")


def fig_ui_product():
    f = ui_frame("商品质量分析 / P-2031 无线蓝牙耳机")
    f.box(250, 96, 1290, 96, "", fill="#FFFFFF", edge="#DCE6F2", radius=8)
    f.text(270, 130, "P-2031 无线蓝牙耳机", 26, True, "#262626", anchor="lm")
    f.text(270, 164, "品类：数码配件 / 供应商：东莞声学科技   样本评论 12,846 条", 19, fill=GRAY, anchor="lm")
    f.box(1300, 112, 210, 62, "质量指数 68.5\n等级：中", size=20, bold=True, fill=OFILL, edge=ORANGE, color=ORANGE)

    f.box(250, 212, 560, 400, "", fill="#FFFFFF", edge="#DCE6F2", radius=8)
    f.text(270, 238, "六维质量画像", 22, True, "#404040", anchor="lm")
    cx, cy, R = 530, 430, 130
    labels = ["商品质量", "外观设计", "物流配送", "客服服务", "性价比", "包装完好"]
    vals = [0.86, 0.78, 0.71, 0.60, 0.83, 0.74]
    n = len(labels)
    for ring in (0.33, 0.66, 1.0):
        poly = [(cx + R * ring * math.cos(-math.pi / 2 + 2 * math.pi * i / n),
                 cy + R * ring * math.sin(-math.pi / 2 + 2 * math.pi * i / n)) for i in range(n)]
        f.d.polygon([(p[0] * S, p[1] * S) for p in poly], outline="#D9D9D9")
    for i in range(n):
        ang = -math.pi / 2 + 2 * math.pi * i / n
        f.line([(cx, cy), (cx + R * math.cos(ang), cy + R * math.sin(ang))], color="#E0E0E0", lw=1)
        f.text(cx + (R + 34) * math.cos(ang), cy + (R + 30) * math.sin(ang), labels[i], 17, fill="#404040")
    poly = [(cx + R * vals[i] * math.cos(-math.pi / 2 + 2 * math.pi * i / n),
             cy + R * vals[i] * math.sin(-math.pi / 2 + 2 * math.pi * i / n)) for i in range(n)]
    f.d.polygon([(p[0] * S, p[1] * S) for p in poly], fill="#BDD7EE", outline=BLUE, width=2 * S)

    # 左下：近 6 个月趋势
    f.box(250, 626, 560, 202, "", fill="#FFFFFF", edge="#DCE6F2", radius=8)
    f.text(270, 652, "近 6 个月质量指数", 22, True, "#404040", anchor="lm")
    vals6 = [80, 78, 75, 73, 70, 68.5]
    for i, v in enumerate(vals6):
        x = 300 + i * 80
        h = (v - 52) * 3.3
        f.d.rectangle([x * S, (800 - h) * S, (x + 40) * S, 800 * S], fill=BLUE)
        f.text(x + 20, 800 - h - 16, "%.0f" % v, 17, fill=GRAY)
        f.text(x + 20, 816, "%d月" % (5 + i), 16, fill=GRAY)

    f.box(830, 212, 710, 190, "", fill="#FFFFFF", edge="#DCE6F2", radius=8)
    f.text(850, 238, "情感分布（近 90 天）", 22, True, "#404040", anchor="lm")
    seg = [("好评 71.3%", 0.713, GREEN), ("中评 17.9%", 0.179, YELLOW), ("差评 10.8%", 0.108, RED)]
    x = 850
    for t, v, col in seg:
        w = 660 * v
        f.d.rectangle([x * S, 270 * S, (x + w) * S, 306 * S], fill=col)
        if v > 0.15:
            f.text(x + w / 2, 288, t, 18, fill="#FFFFFF")
        x += w
    f.text(850, 330, "差评关键词：连接断连、续航虚标、佩戴不适、底噪明显", 18, fill="#404040", anchor="lm")
    f.text(850, 364, "疑似刷评 128 条（1.0%），已从指标中降权", 18, fill=ORANGE, anchor="lm")

    f.box(830, 422, 710, 406, "", fill="#FFFFFF", edge="#DCE6F2", radius=8)
    f.text(850, 448, "代表性评论（按方面抽取）", 22, True, "#404040", anchor="lm")
    items = [
        ("差评 · 连接稳定性", "地铁里断连三次，左右耳不同步，基本没法用。"),
        ("差评 · 续航", "标称 8 小时，实际 4 小时就没电，虚标严重。"),
        ("好评 · 音质", "这个价位低音表现不错，通勤够用。"),
        ("差评 · 佩戴", "耳塞偏硬，戴半小时耳朵疼。"),
    ]
    for i, (tag, txt) in enumerate(items):
        y = 500 + i * 80
        f.text(850, y, tag, 17, True, RED if "差评" in tag else GREEN, anchor="lm")
        f.text(850, y + 28, txt, 17, fill="#404040", anchor="lm")
    return f.save("fig8_2_ui_product.png")


# ---------------------------------------------------------------- 图11-1 甘特图
def fig_gantt():
    f = Fig(1600, 740)
    tasks = [
        ("需求调研与可行性分析", 1, 2, BLUE),
        ("需求规格说明书编写", 2, 3, BLUE),
        ("系统总体设计与数据库设计", 3, 4, "#8FAADC"),
        ("数据接入与治理模块", 5, 6, GREEN),
        ("评论挖掘算法开发与调优", 5, 8, GREEN),
        ("后端服务与接口开发", 6, 9, ORANGE),
        ("前端界面与可视化开发", 7, 10, ORANGE),
        ("系统集成与联调", 10, 11, "#A9D18E"),
        ("测试与缺陷修复", 11, 12, "#FFC000"),
        ("部署、验收与文档答辩", 12, 12, GRAY),
    ]
    left, top, right = 420, 110, 1560
    ww = (right - left) / 12.0
    f.text(30, top - 40, "阶段 / 任务", 22, True, "#404040", anchor="lm")
    for w in range(1, 13):
        x = left + (w - 1) * ww
        f.text(x + ww / 2, top - 40, "W%d" % w, 18, fill=GRAY)
        f.line([(x, top - 20), (x, top + len(tasks) * 58)], color="#EDEDED", lw=1)
    f.line([(right, top - 20), (right, top + len(tasks) * 58)], color="#EDEDED", lw=1)
    f.line([(left, top - 20), (left, top + len(tasks) * 58)], color="#EDEDED", lw=1)
    for i, (name, s, e, col) in enumerate(tasks):
        y = top + i * 58 + 26
        f.text(30, y, name, 20, fill="#262626", anchor="lm")
        x1 = left + (s - 1) * ww
        x2 = left + e * ww
        f.d.rectangle([x1 * S, (y - 15) * S, x2 * S, (y + 15) * S], fill=col, outline=col)
        f.text((x1 + x2) / 2, y, "%d 周" % (e - s + 1), 17, fill="#FFFFFF")

    for wk, label in [(3, "M1"), (4, "M2"), (8, "M3"), (10, "M4"), (12, "M5")]:
        x = left + (wk - 1) * ww + 10
        f.d.polygon([(x * S, (40 - 8) * S), ((x + 8) * S, (40) * S),
                     (x * S, (40 + 8) * S), ((x - 8) * S, (40) * S)], fill=RED)
        f.text(x + 14, 40, label, 18, True, RED, anchor="lm")
    return f.save("fig11_1_gantt.png")


if __name__ == "__main__":
    fig_arch()
    fig_flow()
    fig_usecase()
    fig_func()
    fig_dfd()
    fig_er()
    fig_ui_dashboard()
    fig_ui_product()
    fig_gantt()


# -*- coding: utf-8 -*-
"""8 周精简版（5 模块）插图：复用 srs_figures.Fig 的绘图能力。"""
import math
import os

import srs_figures as sf
from srs_figures import (Fig, S, NAVY, BLUE, FILL, ORANGE, OFILL, YELLOW, YFILL,
                         GREEN, GFILL, GRAY, LGRAY, RED)

BASE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- 图3-1 架构
def fig_arch():
    f = Fig(1600, 660)
    labels = ["展示层", "服务层", "算法层", "数据层"]
    ys = [30, 150, 270, 390]
    bands = [
        ["质量驾驶舱", "商品质量分析", "预警与处置", "报表导出"],
        ["认证与权限", "评论服务", "质量指数服务", "预警服务", "报表服务"],
        ["文本预处理", "情感分析", "方面识别", "关键词提取", "刷评规则"],
        ["MySQL\n业务库", "Redis\n缓存", "数据集与\n模型文件"],
    ]
    for i, (lab, items) in enumerate(zip(labels, bands)):
        y = ys[i]
        f.box(40, y, 110, 100, lab, fill=NAVY, edge=NAVY, size=26, bold=True, color="#FFFFFF")
        n = len(items)
        gap = 10
        w = (1395 - gap * (n - 1)) / n
        for j, it in enumerate(items):
            f.box(165 + j * (w + gap), y, w, 100, it, size=26)

    f.box(40, 510, 1520, 110, "", fill=LGRAY, edge="#BFBFBF")
    f.text(96, 565, "支撑层", 24, True, "#404040")
    sup = ["RBAC 权限", "操作日志", "定时调度", "Docker 部署"]
    w = (1310 - 10 * 3) / 4
    for j, it in enumerate(sup):
        f.box(175 + j * (w + 10), 528, w, 74, it, fill="#FFFFFF", edge="#BFBFBF", size=23)
    return f.save("v2_arch.png")


# ---------------------------------------------------------------- 图4-1 业务流程
def fig_flow():
    f = Fig(1600, 380)
    steps = [("① 评论接入", "公开数据集 / CSV"), ("② 清洗与治理", "去重·脱敏·校验"),
             ("③ 评论挖掘", "情感·方面·刷评"), ("④ 质量指数", "六维加权·分级"),
             ("⑤ 预警与处置", "规则判定·记录")]
    w, gap, y = 280, 40, 70
    for i, (t, sub) in enumerate(steps):
        x = 20 + i * (w + gap)
        f.box(x, y, w, 110, "", fill=FILL, edge=BLUE, size=26)
        f.text(x + w / 2, y + 38, t, 26, True, NAVY)
        f.text(x + w / 2, y + 80, sub, 20, fill=GRAY)
        if i:
            f.arrow([(x - gap + 2, y + 55), (x - 4, y + 55)], color="#7F7F7F", head=9)

    f.arrow([(20 + 4 * (w + gap) + w / 2, y + 110), (20 + 4 * (w + gap) + w / 2, 250),
             (20 + w / 2, 250), (20 + w / 2, y + 114)],
            color=ORANGE, head=9, dash=True)
    f.text(800, 232, "处置完成后的复评结果回写，下一周期重新计算", 20, fill=ORANGE)
    f.text(800, 320, "每一环节均可单独重跑：换数据只重跑①—④，改规则只重跑④—⑤", 20, fill=GRAY)
    return f.save("v2_flow.png")


# ---------------------------------------------------------------- 图4-2 用例图
def fig_usecase():
    f = Fig(1600, 800)
    f.box(300, 30, 1000, 730, "", fill="#FFFFFF", edge="#8EA9DB", lw=2, radius=6)
    f.text(800, 66, "电商商品评论质量分析系统", 26, True, BLUE)

    actors = {"质量管理员": (160, 220), "数据分析师": (160, 480), "定时任务": (1430, 600)}
    for name, (cx, cy) in actors.items():
        f.actor(cx, cy, name)

    ucs = [
        ("导入评论数据", 520, 160), ("执行挖掘分析", 800, 160), ("配置质量指标", 1080, 160),
        ("查看质量驾驶舱", 520, 330), ("查看商品画像", 800, 330), ("配置预警规则", 1080, 330),
        ("预警处置", 520, 500), ("处置记录", 800, 500), ("报表导出", 1080, 500),
        ("基础数据管理", 800, 670), ("任务调度监控", 1080, 670),
    ]
    idx = {u[0]: (u[1], u[2]) for u in ucs}
    assoc = {
        "质量管理员": ["导入评论数据", "查看质量驾驶舱", "查看商品画像", "预警处置",
                       "处置记录", "报表导出", "配置预警规则"],
        "数据分析师": ["执行挖掘分析", "查看质量驾驶舱", "报表导出", "配置质量指标", "基础数据管理"],
        "定时任务": ["任务调度监控", "配置预警规则"],
    }
    for a, lst in assoc.items():
        ax, ay = actors[a]
        for u in lst:
            ux, uy = idx[u]
            if ax < 800:
                f.line([(ax + 34, ay), (ux - 118, uy)], color="#9E9E9E", lw=1.5)
            else:
                f.line([(ax - 34, ay), (ux + 118, uy)], color="#9E9E9E", lw=1.5)

    for name, cx, cy in ucs:
        f.ellipse(cx, cy, 118, 42, name, size=21, fill=YFILL, edge=YELLOW)
    return f.save("v2_usecase.png")


# ---------------------------------------------------------------- 图5-1 功能结构
def fig_func():
    f = Fig(1600, 380)
    f.box(480, 24, 640, 68, "电商商品评论数据挖掘与产品质量管理系统",
          size=24, bold=True, fill=NAVY, edge=NAVY, color="#FFFFFF")
    mods = ["M1 数据接入", "M2 评论挖掘", "M3 质量指数", "M4 预警与处置", "M5 可视化报表"]
    w, gap = 280, 35
    x0 = 30
    f.line([(800, 92), (800, 140)], color="#404040", lw=2)
    f.line([(x0 + w / 2, 140), (x0 + 4 * (w + gap) + w / 2, 140)], color="#404040", lw=2)
    for i, m in enumerate(mods):
        x = x0 + i * (w + gap)
        f.line([(x + w / 2, 140), (x + w / 2, 180)], color="#404040", lw=2)
        f.box(x, 180, w, 90, m, size=25, bold=True)
    f.text(800, 320, "五个模块构成“接入—挖掘—度量—处置—呈现”的最小闭环", 21, fill=GRAY)
    return f.save("v2_func.png")


# ---------------------------------------------------------------- 图7-1 数据流图
def fig_dfd():
    f = Fig(1600, 640)

    def proc(x, y, code, name):
        f.box(x, y, 200, 100, "", fill="#FFFFFF", edge=BLUE, radius=8)
        f.text(x + 100, y + 32, code, 20, True, BLUE)
        f.text(x + 100, y + 68, name, 24, True)

    def store(x, y, code, name):
        f.d.rectangle([x * S, y * S, (x + 200) * S, (y + 80) * S], fill="#FFFFFF",
                      outline="#404040", width=2 * S)
        f.line([(x + 52, y), (x + 52, y + 80)], color="#404040", lw=2)
        f.text(x + 26, y + 40, code, 20, True, "#404040")
        f.text(x + 126, y + 40, name, 22, True)

    f.box(40, 80, 170, 80, "评论数据源", size=24, fill="#FFFFFF", edge="#404040", radius=4)
    f.box(40, 290, 170, 80, "质量管理员", size=24, fill="#FFFFFF", edge="#404040", radius=4)

    proc(280, 70, "P1", "采集与治理")
    proc(610, 70, "P2", "挖掘分析")
    proc(940, 70, "P3", "指数与预警")

    store(280, 420, "D1", "评论库")
    store(610, 420, "D2", "分析结果库")
    store(940, 420, "D3", "指标与预警库")

    f.arrow([(210, 120), (278, 120)], head=9)
    f.text(244, 100, "原始评论", 17, fill=GRAY)
    f.arrow([(480, 120), (608, 120)], head=9)
    f.text(544, 100, "结构化评论", 17, fill=GRAY)
    f.arrow([(810, 120), (938, 120)], head=9)
    f.text(874, 100, "情感/方面结果", 17, fill=GRAY)

    f.arrow([(380, 170), (380, 420)], head=9, both=True)
    f.text(392, 295, "读写评论", 18, fill=GRAY, anchor="lm")
    f.arrow([(710, 170), (710, 420)], head=9, both=True)
    f.text(722, 295, "读写分析结果", 18, fill=GRAY, anchor="lm")
    f.arrow([(1040, 170), (1040, 420)], head=9, both=True)
    f.text(1052, 295, "读写指标与预警", 18, fill=GRAY, anchor="lm")

    f.arrow([(210, 330), (1100, 330), (1100, 418)], head=9, dash=True)
    f.text(250, 312, "处置指令", 18, fill=GRAY)

    f.arrow([(1040, 500), (1040, 552), (125, 552), (125, 372)], head=9)
    f.text(660, 535, "质量报告 / 预警通知", 18, fill=GRAY)
    return f.save("v2_dfd.png")


# ---------------------------------------------------------------- 图7-2 ER
def fig_er():
    f = Fig(1600, 520)

    def ent(x, y, w, name, fields, edge=BLUE, fill=FILL):
        h = 44 + 34 * len(fields)
        f.box(x, y, w, h, "", fill=fill, edge=edge, radius=6)
        f.d.rectangle([x * S, y * S, (x + w) * S, (y + 44) * S], fill=edge)
        f.text(x + w / 2, y + 22, name, 24, True, "#FFFFFF")
        for i, fd in enumerate(fields):
            f.text(x + 14, y + 44 + 17 + 34 * i, fd, 22, anchor="lm", align="left")
        return (x, y, w, h)

    ent(50, 60, 200, "供应商", ["PK 供应商编号", "名称 / 联系方式"], edge=NAVY)
    ent(310, 60, 230, "商品", ["PK 商品编号", "名称 / 品牌 / 品类", "FK 供应商编号"])
    ent(600, 60, 260, "评论", ["PK 评论编号", "FK 商品编号", "评分 / 内容 / 时间"], edge=GREEN)
    ent(920, 60, 290, "分析结果", ["PK 结果编号", "FK 评论编号", "情感 / 方面 / 刷评概率"], edge=GREEN)
    ent(50, 330, 200, "品类", ["PK 品类编号", "名称 / 上级品类"], edge=NAVY)
    ent(360, 330, 280, "质量指数", ["PK 指数编号", "FK 商品编号", "周期 / 得分 / 等级"], edge=ORANGE)
    ent(760, 330, 260, "预警处置", ["PK 预警编号", "FK 商品编号", "规则 / 级别 / 状态"], edge=ORANGE)

    def rel_h(x1, x2, y, name):
        f.line([(x1, y), (x2, y)], color="#7F7F7F", lw=2)
        f.text((x1 + x2) / 2, y - 20, name, 19, fill=GRAY)
        f.text(x1 + 14, y + 18, "1", 19, fill="#404040")
        f.text(x2 - 14, y + 18, "N", 19, fill="#404040")

    rel_h(250, 310, 128, "供货")
    rel_h(540, 600, 128, "拥有")
    rel_h(860, 920, 128, "产生")
    rel_h(640, 760, 400, "触发")

    # 商品 → 质量指数
    f.line([(500, 196), (500, 330)], color="#7F7F7F", lw=2)
    f.text(516, (196 + 330) / 2, "评价", 19, fill=GRAY, anchor="lm")
    f.text(512, 214, "1", 19, fill="#404040", anchor="lm")
    f.text(512, 312, "N", 19, fill="#404040", anchor="lm")

    # 品类 → 商品
    f.line([(150, 330), (150, 250), (420, 250), (420, 196)], color="#7F7F7F", lw=2)
    f.text(158, 312, "1", 19, fill="#404040", anchor="lm")
    f.text(430, 214, "N", 19, fill="#404040", anchor="lm")
    f.text(160, 268, "归类", 19, fill=GRAY, anchor="lm")
    return f.save("v2_er.png")


# ---------------------------------------------------------------- 图8-1 驾驶舱
def ui_frame(title):
    f = Fig(1600, 900)
    f.d.rectangle([0, 0, 1600 * S, 900 * S], fill="#FFFFFF")
    f.box(16, 16, 1568, 868, "", fill="#FFFFFF", edge="#BFBFBF", radius=8, lw=1.5)
    f.d.rectangle([16 * S, 16 * S, 1584 * S, 74 * S], fill="#F7F9FC")
    f.text(40, 45, title, 26, True, NAVY, anchor="lm")
    f.text(1522, 45, "质量管理员", 23, fill=GRAY, anchor="rm")
    f.d.polygon([(1534 * S, 40 * S), (1548 * S, 40 * S), (1541 * S, 50 * S)], fill=GRAY)
    f.d.rectangle([16 * S, 75 * S, 226 * S, 884 * S], fill="#F7F9FC")
    menu = ["质量驾驶舱", "商品质量分析", "评论挖掘", "预警与处置", "系统管理"]
    for i, m in enumerate(menu):
        y = 112 + i * 54
        if i == 0:
            f.d.rectangle([16 * S, (y - 22) * S, 226 * S, (y + 22) * S], fill="#DCE6F2")
        f.text(126, y, m, 22, i == 0, NAVY if i == 0 else "#404040")
    return f


def fig_dashboard():
    f = ui_frame("电商评论质量分析平台 / 质量驾驶舱")
    kpis = [("在监商品", "1,286", "较上周 +12"), ("平均质量指数", "82.4", "较上周 +1.8"),
            ("本周新增预警", "17", "红色 3 条"), ("待处置预警", "9", "逾期 2 条")]
    for i, (k, v, s) in enumerate(kpis):
        x = 250 + i * 330
        f.box(x, 96, 300, 110, "", fill="#FFFFFF", edge="#DCE6F2", radius=8)
        f.text(x + 18, 128, k, 20, fill=GRAY, anchor="lm")
        f.text(x + 18, 168, v, 34, True, NAVY, anchor="lm")
        f.text(x + 200, 168, s, 18, fill="#548235", anchor="lm")

    f.box(250, 226, 1290, 270, "", fill="#FFFFFF", edge="#DCE6F2", radius=8)
    f.text(270, 252, "质量指数趋势（近 30 天）", 22, True, "#404040", anchor="lm")
    ox, oy, cw, ch = 300, 460, 1200, 150
    for i in range(5):
        y = oy - ch * i / 4
        f.line([(ox, y), (ox + cw, y)], color="#E7E6E6", lw=1)
        f.text(ox - 16, y, str(70 + i * 5), 18, fill="#808080", anchor="rm")
    pts = [(ox + cw * i / 29, oy - ch * (0.45 + 0.25 * math.sin(i / 4.0) + 0.18 * i / 29))
           for i in range(30)]
    f.line(pts, color=BLUE, lw=3)
    f.line([(x, y + 24) for x, y in pts], color=ORANGE, lw=2, dash=True)
    for i in range(0, 30, 5):
        f.text(ox + cw * i / 29, oy + 22, "10-%02d" % (i + 1), 16, fill="#808080")
    f.text(1520, 250, "综合指数", 18, fill=BLUE, anchor="rm")
    f.text(1520, 274, "差评影响", 18, fill=ORANGE, anchor="rm")

    f.box(250, 516, 620, 300, "", fill="#FFFFFF", edge="#DCE6F2", radius=8)
    f.text(270, 542, "质量维度得分", 22, True, "#404040", anchor="lm")
    dims = [("商品质量", 0.86), ("外观设计", 0.78), ("物流配送", 0.71),
            ("客服服务", 0.69), ("性价比", 0.83)]
    for i, (d, v) in enumerate(dims):
        y = 590 + i * 44
        f.text(290, y, d, 19, fill="#404040", anchor="lm")
        f.d.rectangle([390 * S, (y - 11) * S, 800 * S, (y + 11) * S], fill="#EDF3FB")
        f.d.rectangle([390 * S, (y - 11) * S, (390 + 410 * v) * S, (y + 11) * S], fill=BLUE)
        f.text(825, y, "%.2f" % v, 19, fill=GRAY, anchor="lm")

    f.box(890, 516, 650, 300, "", fill="#FFFFFF", edge="#DCE6F2", radius=8)
    f.text(910, 542, "最新质量预警", 22, True, "#404040", anchor="lm")
    rows = [("红色", "P-2031 无线耳机", "差评率 7 日突增 62%"),
            ("橙色", "P-1187 保温杯", "方面“密封性”情感骤降"),
            ("黄色", "P-0862 运动鞋", "疑似刷评占比 31%"),
            ("橙色", "P-1744 充电宝", "质量指数跌破 70")]
    for i, (lv, name, desc) in enumerate(rows):
        y = 590 + i * 52
        col = {"红色": RED, "橙色": ORANGE, "黄色": YELLOW}[lv]
        f.box(910, y - 16, 46, 32, lv[0], fill=col, edge=col, size=20, color="#FFFFFF", radius=4)
        f.text(970, y, name, 19, fill="#262626", anchor="lm")
        f.text(1160, y, desc, 18, fill=GRAY, anchor="lm")
    return f.save("v2_dashboard.png")


# ---------------------------------------------------------------- 图11-1 甘特图
def fig_gantt():
    f = Fig(1600, 620)
    tasks = [
        ("需求确认与方案设计", 1, 1, BLUE),
        ("数据接入与治理", 2, 3, GREEN),
        ("情感与刷评基线", 2, 4, GREEN),
        ("弱监督标注与方面识别", 4, 5, GREEN),
        ("质量指数与后端接口", 4, 6, ORANGE),
        ("驾驶舱与画像页面", 5, 7, ORANGE),
        ("预警处置与摘要", 6, 7, ORANGE),
        ("测试、部署与文档", 7, 8, "#A9D18E"),
        ("答辩准备", 8, 8, GRAY),
    ]
    left, top, right = 420, 110, 1560
    ww = (right - left) / 8.0
    f.text(30, top - 40, "阶段 / 任务", 22, True, "#404040", anchor="lm")
    for w in range(1, 9):
        x = left + (w - 1) * ww
        f.text(x + ww / 2, top - 40, "W%d" % w, 18, fill=GRAY)
        f.line([(x, top - 20), (x, top + len(tasks) * 52)], color="#EDEDED", lw=1)
    f.line([(right, top - 20), (right, top + len(tasks) * 52)], color="#EDEDED", lw=1)
    f.line([(left, top - 20), (left, top + len(tasks) * 52)], color="#EDEDED", lw=1)
    for i, (name, s, e, col) in enumerate(tasks):
        y = top + i * 52 + 24
        f.text(30, y, name, 20, fill="#262626", anchor="lm")
        x1 = left + (s - 1) * ww
        x2 = left + e * ww
        f.d.rectangle([x1 * S, (y - 14) * S, x2 * S, (y + 14) * S], fill=col, outline=col)
        f.text((x1 + x2) / 2, y, "%d 周" % (e - s + 1), 17, fill="#FFFFFF")

    for wk, label in [(2, "M1 数据可用"), (4, "M2 基线达标"), (6, "M3 功能完整"), (8, "M4 验收")]:
        x = left + (wk - 1) * ww + 12
        f.d.polygon([(x * S, (40 - 8) * S), ((x + 8) * S, 40 * S),
                     (x * S, (40 + 8) * S), ((x - 8) * S, 40 * S)], fill=RED)
        f.text(x + 16, 40, label, 17, True, RED, anchor="lm")
    return f.save("v2_gantt.png")


# ---------------------------------------------------------------- 图8-2 商品画像
def fig_product():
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
    return f.save("v2_product.png")


if __name__ == "__main__":
    fig_arch()
    fig_flow()
    fig_usecase()
    fig_func()
    fig_dfd()
    fig_er()
    fig_dashboard()
    fig_product()
    fig_gantt()


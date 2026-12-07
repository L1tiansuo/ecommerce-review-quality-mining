# -*- coding: utf-8 -*-
"""文档数字一致性检查。

从运行中的系统（MySQL 容器）与评测产物（docs/metrics.json、data/eval/annotation_quality.json）
取出「当前真实值」，再扫 docs/*.md，找出关键指标被写错的地方。

用法：
    python scripts/check_docs.py          # 只报问题
    python scripts/check_docs.py -v       # 同时列出每条命中

退出码：严格档（描述"现在"的文档）出现不一致 → 1；仅宽松档（含历史表格）→ 0，只提醒。
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
DOCKER = r"D:\Develop\Tools\Docker\resources\bin\docker.exe"
MYSQL_CT = "quality-review-mysql-1"

STRICT = ["组员启动说明.md", "展示流程.md", "README.md"]
LENIENT = ["测试报告.md", "设计与开发指南.md", "需求冲突与验收映射.md"]


def sh(args, stdin_text=None):
    p = subprocess.run(args, input=stdin_text, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.stdout.strip()


def mysql(sql):
    out = sh([DOCKER, "exec", "-i", MYSQL_CT, "sh", "-lc",
              'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" qr --batch --skip-column-names'],
             stdin_text=sql)
    return [line.split("\t") for line in out.splitlines() if line.strip()]


def load_json(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def live_facts():
    f = {}
    try:
        r = mysql("SELECT COUNT(*), SUM(level=3), SUM(level=2), SUM(level=1) FROM alert;")[0]
        f["预警总数"] = int(float(r[0]))
        f["红色"] = int(float(r[1]))
        f["橙色"] = int(float(r[2]))
        f["黄色"] = int(float(r[3]))
        f["待处置"] = int(float(mysql("SELECT COUNT(*) FROM alert WHERE status=0;")[0][0]))
        f["在监商品"] = int(float(mysql("SELECT COUNT(*) FROM product;")[0][0]))
        f["评论数"] = int(float(mysql("SELECT COUNT(*) FROM review;")[0][0]))
        r = mysql("""SELECT ROUND(AVG(qi),2), COUNT(*) FROM quality_index
                     WHERE period_start=(SELECT MAX(period_start) FROM quality_index);""")[0]
        f["平均QI"] = float(r[0])
        f["已出指数"] = int(float(r[1]))
    except Exception as e:
        f["_db_error"] = str(e)[:120]

    m = load_json("docs/metrics.json")
    sent = m.get("sentiment") or {}
    if sent.get("macro_f1") is not None:
        f["情感F1"] = round(float(sent["macro_f1"]), 3)
    asp = m.get("aspect") or {}
    if asp.get("precision") is not None:
        f["方面P"] = round(float(asp["precision"]), 3)
        f["方面R"] = round(float(asp.get("recall", 0)), 3)
    q = load_json("data/eval/annotation_quality.json")
    if q.get("kappa") is not None:
        f["Kappa"] = round(float(q["kappa"]), 3)
    return f


# (标签, 事实键, 命中正则（第 1 组为数字）, 允许的写法)
CHECKS = [
    ("预警总数", "预警总数", r"预警总数[^0-9\n]{0,8}(\d[\d,]*)", None),
    ("红色条数", "红色", r"红(?:色)?\s*(\d+)\s*条", None),
    ("待处置", "待处置", r"待处置[^0-9\n]{0,8}(\d[\d,]*)", None),
    ("在监商品", "在监商品", r"在监(?:商品)?[^0-9\n]{0,6}(\d{1,3}(?:,\d{3})+|\d{3,5})", None),
    ("评论总数", "评论数", r"(\d[\d,]{4,})\s*条评论", None),
    ("评论总数(万)", "评论数", r"(\d+\.?\d*)\s*万条评论", "wan"),
    ("平均QI", "平均QI", r"平均(?:质量指数|QI|质量得分)[^0-9\n]{0,6}(\d+\.?\d*)", None),
    ("情感F1", "情感F1", r"(?:macro[- ]?F1|宏平均\s?F1)[^0-9\n]{0,10}(0\.\d+)", None),
    ("Kappa", "Kappa", r"[Kk]appa[^0-9\n]{0,6}(0\.\d+)", None),
    ("方面P", "方面P", r"精确率[^0-9\n]{0,10}(0\.\d+)", None),
    ("方面R", "方面R", r"召回率[^0-9\n]{0,10}(0\.\d+)", None),
]


SCENARIO_LO, SCENARIO_HI = 900000001, 900000005


def integrity():
    """库内数据完整性断言：文档数字对了，但数据本身缺一块，一样等于没说。"""
    problems = []
    try:
        n_rev = int(float(mysql("SELECT COUNT(*) FROM review;")[0][0]))
        n_ana = int(float(mysql("SELECT COUNT(*) FROM review_analysis;")[0][0]))
        if n_ana != n_rev:
            problems.append(
                "分析记录不完整：review_analysis %d 条 / review %d 条（%.1f%%），"
                "预计算可能被中断；规则读不到这部分评论" % (n_ana, n_rev, 100.0 * n_ana / max(n_rev, 1)))

        rows = mysql("""SELECT r.product_id, COUNT(a.id) FROM review r
                          LEFT JOIN review_analysis a ON a.review_id = r.id
                         WHERE r.product_id BETWEEN %d AND %d
                         GROUP BY r.product_id;""" % (SCENARIO_LO, SCENARIO_HI))
        ana = {int(float(p)): int(float(c)) for p, c in rows} if rows else {}
        for pid in range(SCENARIO_LO, SCENARIO_HI + 1):
            if ana.get(pid, 0) == 0:
                # GROUP BY 查询在本机 mysql 客户端上偶发返回空，逐商品再核一次
                try:
                    ana[pid] = int(float(mysql(
                        "SELECT COUNT(*) FROM review r JOIN review_analysis a ON a.review_id = r.id "
                        "WHERE r.product_id = %d;" % pid)[0][0]))
                except Exception:
                    ana[pid] = 0
            if ana.get(pid, 0) == 0:
                problems.append("剧本商品 %d 没有任何分析记录，预警规则无从判定" % pid)

        for pid in range(SCENARIO_LO, SCENARIO_HI + 1):
            try:
                lvl = int(float(mysql(
                    "SELECT COALESCE(MAX(level),0) FROM alert WHERE product_id = %d;" % pid)[0][0]))
            except Exception:
                lvl = 0
            if lvl != 3:
                problems.append("剧本商品 %d 未产生红色预警（当前最高级别 %d）" % (pid, lvl))
    except Exception as e:
        problems.append("完整性检查无法执行：%s" % str(e)[:120])
    return problems


def same(kind, text, expected):
    v = float(text.replace(",", ""))
    if kind == "wan":
        # 「12.6 万」这种写法只保留一位小数，允许 ±1500 的换算误差
        return abs(v * 10000 - expected) <= 1500
    if isinstance(expected, float):
        return abs(v - expected) <= (0.01 if expected < 1 else 0.06)
    return abs(v - expected) < 0.5


def scan(fname, facts, verbose=False):
    path = os.path.join(DOCS, fname)
    if not os.path.exists(path):
        return []
    problems = []
    for i, line in enumerate(open(path, encoding="utf-8").read().splitlines(), 1):
        for label, key, pattern, kind in CHECKS:
            if key not in facts:
                continue
            for m in re.finditer(pattern, line):
                got = m.group(1)
                if same(kind, got, facts[key]):
                    if verbose:
                        print("  ok   %s:%d %s=%s" % (fname, i, label, got))
                    continue
                problems.append((fname, i, label, facts[key], got, line.strip()[:88]))
    return problems


def main():
    verbose = "-v" in sys.argv
    facts = live_facts()
    if "_db_error" in facts:
        print("[warn] 数据库不可用，跳过库内指标：", facts["_db_error"])
    print("当前真实值：")
    for k, v in facts.items():
        if not k.startswith("_"):
            print("  %-10s %s" % (k, v))

    strict_problems, lenient_problems = [], []
    for f in STRICT:
        strict_problems += scan(f, facts, verbose)
    for f in LENIENT:
        lenient_problems += scan(f, facts, verbose)

    def dump(title, items):
        if not items:
            return
        print("\n%s（%d 处）" % (title, len(items)))
        for fname, line, label, cur, got, text in items:
            print("  %s:%d  %s：写成 %s，应为 %s\n      %s" % (fname, line, label, got, cur, text))

    dump("严格档不一致", strict_problems)
    dump("宽松档疑似旧值（可能属历史表格，仅提醒）", lenient_problems)

    integral = integrity()
    db_down = bool(facts.get("_db_error"))
    if db_down:
        print("\n数据完整性：跳过（数据库不可用，先 docker compose up -d）")
        integral = []
    elif integral:
        print("\n数据完整性（%d 处）" % len(integral))
        for p in integral:
            print("  " + p)
    else:
        print("\n数据完整性：分析记录与评论数一致，五个剧本商品均有分析记录且各自红色报警。")

    if not strict_problems and not lenient_problems and not integral:
        print("\n全部一致。")
    return 1 if (strict_problems or integral) else 0


if __name__ == "__main__":
    sys.exit(main())

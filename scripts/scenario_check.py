"""剧本校验：从运行中的 mysql 容器导出五个教学剧本的真实判定结果。

沿用 AlertService 的口径：最新一期指数 + 近 7 日窗口的刷评/差评占比。
输出 docs/scenario_check.json，供答辩 PPT 第 32 页与测试报告核对。

用法：python scripts/scenario_check.py [--container quality-review-mysql-1]
"""
import json
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "scenario_check.json"
CONTAINER = "quality-review-mysql-1"
USER, PASSWORD, DB = "qr", "QrLocal2026!", "qr"
PRODUCTS = {
    "S-01": 900000001,
    "S-02": 900000002,
    "S-03": 900000003,
    "S-04": 900000004,
    "S-05": 900000005,
}


def query(sql):
    cmd = ["docker", "exec", "-i", CONTAINER, "mysql", "-u" + USER, "-p" + PASSWORD,
           DB, "-N", "-B", "-e", sql]
    done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if done.returncode != 0:
        sys.exit("mysql 查询失败：\n" + done.stderr.strip())
    return [line.split("\t") for line in done.stdout.splitlines() if line.strip()]


def main():
    ids = ",".join(str(v) for v in PRODUCTS.values())

    latest = {}
    for pid, qi, grade, pstart, pend, dims in query(
            "SELECT product_id, qi, grade, period_start, period_end, dim_scores "
            "FROM quality_index WHERE product_id IN (%s) "
            "ORDER BY product_id, period_start, id" % ids):
        latest[int(pid)] = {"qi": float(qi), "grade": int(grade),
                            "period_start": pstart, "period_end": pend,
                            "dims": json.loads(dims)}

    alerts = {}
    for pid, level, msg in query(
            "SELECT product_id, level, message FROM alert WHERE product_id IN (%s) "
            "ORDER BY product_id, id" % ids):
        if int(pid) in alerts:
            continue
        hits = json.loads(msg)
        alerts[int(pid)] = {"level": int(level),
                            "rules": [{"rule": h["rule"], "level": h["level"],
                                       "metric": round(float(h["metric"]), 4)}
                                      for h in hits]}

    out = {}
    for code, pid in PRODUCTS.items():
        item = latest.get(pid)
        if not item:
            sys.exit("%s 在 quality_index 中没有记录" % code)
        end = date.fromisoformat(item["period_end"])
        start = (end - timedelta(days=6)).isoformat()
        stop = (end + timedelta(days=1)).isoformat()
        row = query(
            "SELECT COUNT(*) n7, "
            "COALESCE(SUM(CASE WHEN a.fake_prob>=0.3 THEN 1 ELSE 0 END),0) fake7, "
            "COALESCE(SUM(CASE WHEN a.sentiment=-1 THEN 1 ELSE 0 END),0) neg7 "
            "FROM review r JOIN review_analysis a ON r.id=a.review_id "
            "WHERE r.product_id=%d AND r.review_time>='%s' AND r.review_time<'%s'"
            % (pid, start, stop))[0]
        n7, fake7, neg7 = (int(v) for v in row)
        lowest = min(item["dims"], key=lambda d: d["score"])
        alert = alerts.get(pid, {"level": 0, "rules": []})
        out[code] = {
            "product_id": pid,
            "period": item["period_start"][:7],
            "qi": item["qi"],
            "grade": item["grade"],
            "alert_level": alert["level"],
            "rules": alert["rules"],
            "lowest_dim": {"code": lowest["code"], "score": round(lowest["score"], 4),
                           "n": lowest["n"]},
            "fake7_ratio": round(fake7 / n7, 4) if n7 else 0,
            "neg7_ratio": round(neg7 / n7, 4) if n7 else 0,
            "n7": n7,
        }

    payload = {
        "_generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "_source": "%s / quality_index + alert + review_analysis（近 7 日窗口）" % CONTAINER,
        "scenarios": out,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("%-5s %8s %5s %5s  %s" % ("剧本", "QI", "级别", "n7", "命中规则"))
    for code, v in out.items():
        rules = " ".join("R%s" % r["rule"][1] for r in v["rules"]) or "（无）"
        print("%-5s %8.2f %5d %5d  %s" % (code, v["qi"], v["alert_level"], v["n7"], rules))
    print("\n写入 %s" % OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()

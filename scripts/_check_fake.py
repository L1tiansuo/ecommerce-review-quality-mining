# -*- coding: utf-8 -*-
"""检查 analysis.jsonl 覆盖与剧本商品的刷评分布。"""
import json
import csv
from collections import Counter, defaultdict

SEED = r"D:\Learning\Program\quality-review\data\seed"


def main():
    rows = []
    for line in open(SEED + r"\analysis.jsonl", encoding="utf-8"):
        rows.append(json.loads(line))
    print("analysis 行数", len(rows))

    fake = Counter(round(r["fake_prob"], 2) for r in rows)
    print("fake_prob 分布", fake.most_common(6))
    print("fake_prob>=0.65 占比", round(sum(1 for r in rows if r["fake_prob"] >= 0.65) / len(rows), 4))

    rid2pid = {}
    for i, r in enumerate(csv.DictReader(open(SEED + r"\reviews.csv", encoding="utf-8-sig")), 1):
        rid2pid[i] = r["product_id"]

    by_prod = defaultdict(list)
    for r in rows:
        pid = rid2pid.get(int(r["review_id"]))
        by_prod[pid].append(r["fake_prob"])

    for pid in ("900000001", "900000002", "900000003", "900000004", "900000005"):
        v = by_prod.get(pid, [])
        if not v:
            print(pid, "无分析记录")
            continue
        hi = sum(1 for x in v if x >= 0.65)
        print("%s 评论 %d 条，fake>=0.65 %d 条（%.2f），均值 %.3f" % (
            pid, len(v), hi, hi / len(v), sum(v) / len(v)))


if __name__ == "__main__":
    main()

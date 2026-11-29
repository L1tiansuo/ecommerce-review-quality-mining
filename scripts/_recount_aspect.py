# -*- coding: utf-8 -*-
"""用全量 analysis.jsonl 复算：无方面命中的评论占比、命中中强度为 0 的占比。"""
import json

P = r"D:\Learning\Program\quality-review\data\seed\analysis.jsonl"


def main():
    total = 0
    no_hit = 0
    hits = 0
    zero = 0
    for line in open(P, encoding="utf-8"):
        d = json.loads(line)
        total += 1
        a = d.get("aspects") or []
        if not a:
            no_hit += 1
        for x in a:
            hits += 1
            if float(x.get("strength") or 0) == 0:
                zero += 1
    print("评论总数", total)
    print("无方面命中 %d（%.1f%%）" % (no_hit, 100.0 * no_hit / total))
    print("方面命中总数", hits, "| 强度为 0 %d（%.1f%%）" % (zero, 100.0 * zero / hits))
    print("平均每评论方面数 %.2f" % (hits / total))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""按全量 analysis.jsonl 更正方面命中口径：61.6%/37.0% -> 20.4%/18.0%。"""
import io
import os

P = r"D:\Learning\Program\quality-review\docs\测试报告.md"

s = io.open(P, encoding="utf-8").read()

old58 = "| 方面命中稀疏 | 61.6% 的评论没有任何方面命中；命中里 37.0% 强度为 0 | scripts/_diag_dims.py（抽样 2 万条） |"
new58 = ("| 方面命中稀疏 | 全量 12.6 万条：**20.4%** 的评论没有任何方面命中；被命中的方面里 **18.0%** 强度为 0"
         "（早期给出的 61.6% / 37.0% 是在 22% 的不完整分析集上算的，随覆盖缺口一并作废） | scripts/_recount_aspect.py（全量 125 720 条） |")
assert old58 in s
s = s.replace(old58, new58)

old95 = ("| 方面命中（次/评论） | 0.63 | **0.99** |\n"
         "| 零命中评论占比 | 61.6% | **48.7%** |")
new95 = ("| 方面命中（次/评论） | 0.63 | **0.99** |\n"
         "| 零命中评论占比 | 61.6% | **48.7%** |")
assert old95 in s

anchor = "命中 Top5（12.6 万条全量）：content 22,947、price 20,108、durability 15,659、packing 11,214、delivery 10,903。"
new_anchor = (anchor + "\n\n"
              "上表两列都是**纯词表**口径；线上实际运行的是「词表 ∪ 弱监督模型」，"
              "接上模型后全量 12.6 万条复算为：**命中 1.60 次/评论、零命中 20.4%**"
              "（方面命中总数 200 822，其中强度为 0 的 36 064 个占 18.0%）。"
              "前面「根因」表里的 20.4% / 18.0% 就是这组数，口径为 dict∪model。")
assert anchor in s
s = s.replace(anchor, new_anchor)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("updated", os.path.basename(P), len(s))

import io
p = r"D:\Learning\Program\quality-review\docs\测试报告.md"
s = io.open(p, encoding="utf-8").read()
anchor = "一个商品命中多条只生成一条 `MULTI` 预警，取最高级别。"
note = ("一个商品命中多条只生成一条 `MULTI` 预警，取最高级别。\n\n"
        "> 本节数值是该轮的结果（R1 阈值 52/56、预警 241 条）。其后又经历了词表扩到 v2、"
        "接入弱监督模型、连续强度与自适应收缩、阈值重标 59.4/61.2，以及补齐分析数据覆盖，"
        "最终线上为 **349 条（红 130 / 橙 165 / 黄 54）**，见「分析数据覆盖修复（第 3 轮）」一节。")
assert anchor in s
s = s.replace(anchor, note, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")

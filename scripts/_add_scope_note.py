import io
p = r"D:\Learning\Program\quality-review\docs\测试报告.md"
s = io.open(p, encoding="utf-8").read()
anchor = "首轮交付后驾驶舱呈现\u201c所有商品都差\u201d：平均 QI 56.94、1118/1120 个商品有预警、趋势线接近水平。根因与修复如下。"
if anchor not in s:
    anchor = anchor.replace("\u201c", '"').replace("\u201d", '"')
add = (anchor + "\n\n"
       "> 口径提示：本节的前后对比跨了两次彼此独立的改动——指标口径修复（剔除零强度、放松收缩、重标阈值）"
       "与分析数据覆盖补齐（分析记录 28 193 → 125 720 条）。前面说的 1 118 条预警是在 22% 分析覆盖下测的，"
       "后面的 349 条来自完整数据，两者不能直接相减当作单次改动的收益；两次改动各自的效应，"
       "分别见本节表内的分轮数字与「分析数据覆盖修复（第 3 轮）」一节。")
assert anchor in s
s = s.replace(anchor, add, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")

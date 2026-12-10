# 软件需求规格说明书（SRS）

本目录存放《电商商品评论数据挖掘与产品质量管理系统——软件需求分析规格说明书》及其全部生成源码。**说明书是生成的，不要直接改 Word。**

## 目录结构

```
srs/
├─ 电商商品评论数据挖掘与产品质量管理系统-软件需求规格说明书.docx   交付物（34 页）
├─ 电商商品评论数据挖掘与产品质量管理系统-软件需求规格说明书.pdf    同内容 PDF
├─ source/                      正文源（改这里）
│   ├─ build_srs.py             排版库：样式、页眉页脚、表格、图注、分节页码
│   ├─ build_srs_v2.py          装配脚本：导入三章内容并输出 docx
│   ├─ content_v2_1.py          第 1—3 章（引言 / 任务概述 / 可行性）
│   ├─ content_v2_2.py          第 4—6 章（需求获取 / 功能需求 / 非功能需求）
│   └─ content_v2_3.py          第 7—11 章与附录 A、B（数据 / 接口 / 环境 / 验收 / 计划）
├─ figures/                     插图
│   ├─ v2_*.png                 绘制图（架构、流程、用例、功能结构、DFD、ER、甘特）
│   ├─ v3_*.png                 界面实拍（驾驶舱、商品画像）
│   ├─ srs_figures.py           绘图库（Pillow 手绘，2 倍超采样）
│   ├─ figs_v2.py               生成 v2_*.png
│   └─ trim_figs.py             裁剪白边（figs_v2.py 重跑后必须再跑一次）
└─ tools/
    └─ render_pdf.py            PDF 转 PNG，用于逐页目检
```

## 改内容

正文里每个段落、表格、插图都是一个元组，写在 `content_v2_*.py` 的 `BLOCKS` 列表里：

```python
("h1", "7 数据需求"),
("p",  "系统的数据分为三类……"),
("tbl", "表 7-1 数据来源与用途", [表头...], [[行1], [行2]], [列宽...], (居中列,)),
("fig", "v3_dashboard.png", "图 8-1 质量驾驶舱（实拍）", 15.0),
("eq",  "QI = 100 × (……) ≈ 66.5"),
```

- 正文一律用**全角引号** “ ”，用 ASCII `"` 会截断 Python 字符串。
- 表号、图号靠手写，增删表格后要连带改正文里的“见表 X-Y”。
- 改完必须核对数字与实现一致：`python ..\scripts\check_docs.py`（在仓库根跑）。

## 重建

```powershell
$py = "C:\Users\鸡哥\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
cd D:\Learning\Program\quality-review\srs\source
& $py build_srs_v2.py          # 输出到 ..\*.docx
```

再用 Word COM 更新目录域并导出 PDF（目录是域，不更新会留着上次的页码）：

```powershell
$doc = "D:\Learning\Program\quality-review\srs\电商商品评论数据挖掘与产品质量管理系统-软件需求规格说明书.docx"
$w = New-Object -ComObject Word.Application; $w.Visible = $false; $w.DisplayAlerts = 0
$d = $w.Documents.Open($doc, $false, $false)
$d.TablesOfContents.Item(1).Update(); $d.Repaginate()
"pages " + $d.ComputeStatistics(2)
$d.Save(); $d.ExportAsFixedFormat($doc -replace '\.docx$', '.pdf', 17)
$d.Close(0); $w.Quit()
```

目录样式每次都要重设（python-docx 建的 TOC 样式 Word 不认）：`TOC 1` 11pt 加粗、段前 3pt、单倍行距；`TOC 2` 10.5pt、左缩进 0.75cm。

## 目检

```powershell
& $py ..\tools\render_pdf.py ..\*.pdf 26 27   # 指定页渲染到 tools\pages\
```

## 改插图

```powershell
cd ..\figures
& $py figs_v2.py        # 重新生成 v2_*.png
& $py trim_figs.py      # 裁白边，否则 DFD/ER/用例图在 15cm 下字号偏小
```

插图按 15.0 cm 插入（版心 15.4 cm）。原图逻辑宽 1600 px，所以 26 px 的字在文档里约 7.5 pt。

## 页数与版式

- 当前 **34 页**（封面 1 + 目录 2 + 正文 31）。
- 章节不强制分页（`build_srs_v2.py` 里 `B.CHAPTER_BREAK = False`），靠 Heading 1 的 26pt 段前形成间隔。
- 正文 12pt 宋体、行距 1.35、首行缩进 0.85cm；表格 9.5pt、表头重复、行不跨页。

## 与实现的关系

说明书描述的是**当前实现**，不是设想。几处容易过期的数字（在 `scripts/check_docs.py` 里自动核对）：

| 数字 | 当前值 | 来源 |
|---|---|---|
| 商品 / 评论 | 1,120 / 125,720 | MySQL `product` / `review` |
| 平均质量指数 | 65.8（最新一期均值） | `quality_index` |
| 预警总数 / 红色 | 349 / 130 | `alert` |
| 情感 macro-F1 | 0.943（二分类） | `docs/metrics.json` |
| 方面 精确率 / 召回率 | 0.721 / 0.720 | `docs/metrics.json` |
| 标注 Kappa | 0.757 | `data/eval/annotation_quality.json` |

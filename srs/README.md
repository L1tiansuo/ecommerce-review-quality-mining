# 软件需求规格说明书（SRS）

本目录存放《电商商品评论数据挖掘与产品质量管理系统——软件需求规格说明书》及其全部生成源码。**说明书是生成的，不要直接改 Word。**

## 目录结构

```
srs/
├─ 电商商品评论数据挖掘与产品质量管理系统-软件需求规格说明书（旧版）.docx   同一内容的数字编号版（37 页，备查）
├─ 电商商品评论数据挖掘与产品质量管理系统-软件需求规格说明书（旧版）.pdf
├─ 电商商品评论数据挖掘与产品质量管理系统-软件需求规格说明书（最新版）.docx   交付物（37 页，一/（一）编号，提交这份）
├─ 电商商品评论数据挖掘与产品质量管理系统-软件需求规格说明书（最新版）.pdf
├─ 图片1.png                    校徽小图（模板页眉右侧那张，源文件由老师提供）
├─ 软件工程大作业说明书模版.doc      学校模板（版式依据，只读）
├─ source/                      正文源（改这里）
│   ├─ build_srs.py             排版库：样式、页眉页脚、表格、图注、分节页码
│   ├─ build_srs_v2.py          装配脚本（旧版，数字编号）：封面/摘要/修订记录/目录 + 导入三章内容
│   ├─ build_srs_v3.py          装配脚本（最新版，模板编号）：编号改写 + 页眉加校徽 + 公式编号
│   ├─ content_v2_1.py          第 1—3 章（引言 / 任务概述 / 可行性）
│   ├─ content_v2_2.py          第 4—6 章（需求获取 / 功能需求 / 非功能需求）
│   └─ content_v2_3.py          第 7—11 章、参考文献与附录 A、B
├─ figures/                     插图
│   ├─ tpl_logo.png             封面校徽（自模板提取）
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

- 当前 **37 页**（封面 1 + 前置 4：摘要 / 修订记录 / 目录 2 + 正文 32）。
- 章节不强制分页（`build_srs_v2.py` 里 `B.CHAPTER_BREAK = False`），靠 Heading 1 的 24pt 段前形成间隔；参考文献与附录另起一页。
- 正文 12pt 宋体、行距 1.25、首行缩进 0.85cm（= 2 个汉字符）；表格 9.5pt、表头重复、行不跨页。

## 版式对齐《软件工程》大作业说明书模板

模板文件 `软件工程大作业说明书模版.doc` 是版式依据，下列参数在 `build_srs.py` 中落到代码，改版式只改这里：

| 模板要求 | 落地位置 |
|---|---|
| 页边距上下 2.5cm、左右 2cm、装订线 0.5cm | `setup_section()`：`pgMar` 的 `w:gutter` |
| 一级标题 黑体三号加粗居中，单倍行距，段前 24 段后 18 | `setup_styles()` 的 `Heading 1` |
| 二级标题 黑体四号加粗顶左，段前 24 段后 6；三级 黑体小四，段前 12 段后 6 | `Heading 2` / `Heading 3` |
| 正文 宋体小四、两端对齐、首行缩进 2 字符、1.25 倍行距、段前段后 0 | `Normal` 样式 + `para()` |
| 图题置于图下、表题置于表上，宋体五号居中，单倍行距，图 段前 6/段后 12、表 段前 6/段后 6 | `caption()` + `figure()` / `table()` |
| 参考文献、附录 标题黑体小二号加粗居中；内容小四、行距 16 磅、段前段后 0 | `render_blocks()` 的 `h1o` 与 `ref` 分支 |
| 页眉 宋体五号居中、右侧校徽、段下一条 0.75 磅黑色单横线；封面不设页眉 | `setup_section()` 的页眉段 + `HDR`；校徽在 v3 的 `header_with_logo()` |
| 页码 五号黑体加粗居中；前置部分用拉丁数字 | `setup_section()` 的页脚域 + `upperRoman` |
| 摘要页：中文摘要（黑体小二号加粗居中）、正文小四行距 20 磅、关键词 3—8 个（“关键词”三字加粗），题目由页眉承担 | `abstract_page()` + `ABSTRACT` / `KEYWORDS` |
| 封面：校徽 + 《软件工程》大作业说明书 + 题目 + 姓名/学号/教师/学院/班级/时间 | `cover()`，校徽取 `figures/tpl_logo.png` |
| 标题编号「一、 引言」「（一） 编写目的」，图表连续编号「图1」「表1」，公式「式（1）」 | `build_srs_v3.py` 的 `plan_numbering()` / `rewrite()` |

## 两个版本

同一套正文源（`content_v2_*.py`）可以出两版，区别只在装配脚本：

| | 旧版：数字编号（`build_srs_v2.py`） | 最新版：模板编号（`build_srs_v3.py`） |
|---|---|---|
| 一级/二级标题 | `1 引言` / `5.2 M1 数据接入与治理` | `一、 引言` / `（五） M1 数据接入与治理` |
| 图表编号 | `表 5-2` / `图 4-1`（章-序号） | `表1` / `图1`（全文连续，含附录） |
| 公式编号 | `式（5-1）` | `式（1）`，算式右侧加编号，过长自动折行 |
| 交叉引用 | 原样 | `第 10 章`→`第十章`；`5.2 节`→`“M1 数据接入与治理”一节` |
| 页眉 | 文字 + 横线 | 文字 + 右侧校徽 + 横线 |

v3 不改正文源，只在装配时按 `plan_numbering()` 建「旧号→新号」映射，再 `rewrite()` 一遍；因此改内容只需动 `content_v2_*.py`，两版同时生效。若某段引用改写后读起来别扭，在 `build_srs_v3.py` 的 `POLISH` 字典里加一条替换即可。

两版都保留：`（最新版）` 是照老师要求的示例编号，提交用这份；`（旧版）` 留作对照，不进提交包。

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

<!-- ppt-master-schema: design-spec/v1 -->
# 电商商品评论数据挖掘与产品质量管理系统 - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | 电商商品评论数据挖掘与产品质量管理系统 · 课程设计答辩 |
| Canvas Format | ppt169 (1280×720) |
| Page Count | 35 |
| Primary Language | zh-CN |
| Target Audience | 软件工程课程设计答辩评委（3–4 位教师），熟悉软件工程规范，未必了解文本挖掘；已通读提交的说明书与源代码 |
| Communication Intent | 先证明问题真实、指标可信，再证明系统可运行、结果可复现；如实交代未达标项与原因，最后说明分工与后续空间 |
| Desired Audience Outcome | 评委认可这是一次完整的需求—设计—实现—验证闭环；能复述质量指数的构成与区分度的修复过程；相信所有数字都有出处 |
| Core Message / Ask / Action | 我们把非结构化评论变成可比较、可追溯的质量度量，并用 300 条人工金标与 12.6 万条真实评论证明了它；未达标的三项我们主动写明 |
| Delivery Context | 现场投影、讲者主导，20 分钟（演示 3 + 讲解 12 + 问答 5）；同时作为留档材料被单独翻阅 |
| Artifact Afterlife | 提交归档；组员按页复述各自模块；后续可复用为项目介绍 |
| Reading Mode | balanced |
| Content Strategy | balanced — 按答辩逻辑重组源材料，不改变任何事实与数字；所有指标取自 `docs/测试报告.md` 与 `docs/metrics.json` |
| Design Style | 白底学术极简：大留白、细发丝线、青绿结构色、克制的强调色；标题黑体、正文宋体、数据衬线 |
| AI Image Acquisition Path | not applicable（仅用项目自有界面截图） |
| Generation Mode | continuous |
| Spec Refinement | disabled |
| Speaker Notes | disabled — 源材料已足够，避免讲稿与页面重复；讲者按页要点复述 |
| Custom Animations | disabled — 现场投影以稳定翻页为主 |
| Narration Audio | disabled — 现场答辩 |
| Created Date | 2026-11-28 |

## II. Canvas Specification

| Property | Value |
| --- | --- |
| Format | ppt169 |
| Dimensions | 1280 × 720 |
| viewBox | `0 0 1280 720` |
| Margins | 左右 72，上下 44 |
| Content Area | x 72–1208，y 96–664（页眉区 y 44–80，页脚区 y 676–706） |

## III. Visual Theme

### Theme Style

- **Mode**: pyramid
- **Visual style**: custom
- **Mode Behavior**: 每页先给结论句（标题即判断），再用一组证据支撑；章节入口用一句断言收束上一段，全篇按“问题 → 方案 → 实现 → 界面 → 验证 → 交付 → 结论”推进。
- **Visual Style Behavior**: 纯白底、无渐变无阴影；信息靠字号层级、发丝分隔线（1px）与留白分隔；青绿仅用于结构线与关键数字，暖橙只用于风险与未达标项；图表面板不套卡片底色，直接用细网格与数据墨色；标题下加一条 48px 短青绿实线作为每页唯一装饰。
- **Theme**: 把“证据”做成版式——每个论断后面跟一个数字
- **Tone**: 克制、书面、可核查；句式以完整陈述句为主，不用口号式对偶

### Color Scheme

| Role | HEX | Purpose |
| --- | --- | --- |
| Background | #FFFFFF | 全篇底色 |
| Secondary background | #F5F7F6 | 表格斑马行、图表底纹、结论条 |
| Primary | #0C8778 | 结构线、标题短线、关键数字、图表主序列 |
| Accent | #D9822B | 风险、未达标、警示数值 |
| Secondary accent | #2F5597 | 对照序列（基线/品类均值/上一版） |
| Body text | #1F2328 | 正文与标题 |
| Secondary text | #5A6672 | 注释、来源、页脚 |
| Divider | #E3E8E6 | 发丝线、表格边框、图表网格 |

## IV. Typography System

### Font Plan

| Role | Character (Reference) | Primary | English if non-English | Fallback tail |
| --- | --- | --- | --- | --- |
| Title | 黑体，字重强、字面紧 | SimHei | Arial | sans-serif |
| Body | 宋体，书面材料惯用正文 | SimSun | Times New Roman | serif |
| Data | 衬线数字，与正文形成对照 | Cambria | Times New Roman | serif |

- **Title stack**: SimHei, Arial, sans-serif
- **Body stack**: Times New Roman, SimSun, 宋体, serif
- **Data stack**: Cambria, Times New Roman, serif

### Font Size Hierarchy

| Purpose | Anchor Size (px) |
| --- | ---: |
| Body | 22 |
| Title | 40 |
| Subtitle | 28 |
| Annotation | 16 |
| Counter（分栏序号、一致性系数） | 56 |
| Data（封面与 KPI 大数字） | 64 |

## V. Layout Principles

### Deck-wide Direction

- **Hierarchy direction**: 左上角标题 → 一句话结论 → 证据主体 → 右下角落款数据来源
- **Composition tendency**: 结论居左上方、证据占右侧或下方；对比类左右分栏，流程类横向推进，界面类左图右注
- **Cross-page continuity**: 每页右上角固定章节标签（如「三 · 关键实现 4/10」），每页底部固定来源行与全篇页码；界面四页统一采用“整幅截图 + 右侧四条编号注解”
- **Spacing posture**: 证据密集页（dense）与转折页（breathing）交替，章节入口统一 breathe
- **Spacing anchors**: 页面边距 72、块间距 32、分栏间距 40、圆角 0（全篇直角）、正文行高 34、注释行高 26

### 文字排版规则

- 段落一律按实测字宽折行，禁止手写断行，禁止在词中折行
- 单行不得超出版心（x 72–1208）；结论条与上一组证据之间至少留 24px
- 正文使用宋体，标题与栏目名使用黑体，数字大样使用衬线字体

## VI. Icon Usage Specification

- **Primary bundled library**: none

| Icon Path | Suitable Scenarios |
| --- | --- |

## VIII. Image Resource List

| Filename | Dimensions | Ratio | Purpose | Type | Image pattern | Crop Policy | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mining-crop.png | 1440×700 | 2.06 | 评论挖掘任务页整幅截图 | Screenshot | 左侧数据接入 + 右侧任务参数 | adaptive | user | existing | docs/mining.png | text-in-image allowed | P26 主图 |
| profile-crop.png | 1440×1100 | 1.31 | 商品质量画像整幅截图 | Screenshot | 指数头部 + 雷达 + 趋势 + 情感 + 关键词 | adaptive | user | existing | docs/profile.png | text-in-image allowed | P27 主图 |
| alerts-crop.png | 1214×673 | 1.80 | 预警与处置列表整幅截图（去侧栏） | Screenshot | 筛选条 + 分级列表 | adaptive | user | existing | docs/alerts.png | text-in-image allowed | P28 主图 |
| dashboard-live-crop.png | 1440×834 | 1.73 | 质量驾驶舱整幅截图 | Screenshot | 四张 KPI 卡 + 趋势分位带 + 品类排行 | adaptive | user | existing | docs/dashboard.png | text-in-image allowed | P29 主图 |

> 三张界面截图于 2026-11-29 预计算补齐后实机重拍（`tools/shoot_screens.py`，Playwright + 本机 Edge）：驾驶舱 KPI 为 1,120 / 65.8 / 349 / 349，画像 S-01 为 6.9 分，预警列表 349 条且 S-01—S-05 全部标红。

## IX. Content Outline

### Part 1: 封面与结构

#### Slide 01 - 封面

- **Audience move**: 未知 → 知道这是一次有数据支撑的质量度量系统
- **Relationships**: 标题与事实数字左右分置：左侧是主张，右侧是证据
- **Composition**: 左侧 60% 放标题与一句话主张，右侧只放一个衬线大数字与四行事实
- **Title**: 电商商品评论数据挖掘与产品质量管理系统
- **Core message**: 将非结构化评论转化为可比较、可追溯的质量度量
- **Content**: 副标题一句主张；小字「12.6 万条真实评论 · 1,120 个商品 · 13 个月跨度」「300 条人工金标 · Kappa 0.757」「4 个容器 · 一条命令启动」；成员甲乙丙丁；指导教师陈纪龙；2026 年 11 月

#### Slide 02 - 汇报结构

- **Audience move**: 不知道讲什么 → 清楚七个部分与页序
- **Relationships**: 七行索引纵向排列，编号—章节—说明—页码四段对齐
- **Composition**: 七行索引，编号 + 章节名 + 一句话说明 + 页码范围，行间发丝线
- **Title**: 汇报结构
- **Core message**: 全篇 37 页，按“问题—方案—实现—验证—交付—结论”推进
- **Content**: 一 问题与立论（P3—6）、二 需求与方案（P7—13）、三 关键实现（P14—25）、四 系统实现（P26—29）、五 验证（P30—33）、六 工程与交付（P34—36）、七 结论（P37）

### Part 2: 问题与立论

#### Slide 03 - 三个症结

- **Audience move**: 认为评论数据够用 → 认识到三处结构性缺口
- **Relationships**: 三栏等宽并列，栏内自上而下为标记、判断与说明
- **Composition**: 三栏等宽，序号 56px 衬线 + 判断式小标题 + 两行说明；底部结论条
- **Title**: 评论数据无法进入质量决策，症结有三
- **Core message**: 缺的不是数据量，而是折算口径与处置动作
- **Content**: 覆盖率不足（人工抽检不足百分之一）、指标失真（星级粗、易被刷单）、归因困难（只知数量不知方面）

#### Slide 04 - 通用 BI 的能力边界

- **Audience move**: 以为买个报表工具就够 → 看到描述性统计与质量结论的差距
- **Relationships**: 左右两栏对照，中线分隔，左为现状、右为目标
- **Composition**: 左右对照，中线分隔；左侧灰色（工具能给），右侧青绿（指标必须回答）
- **Title**: 通用 BI 可计算统计量，难以给出质量结论
- **Core message**: 四个问题决定系统主线
- **Content**: 左侧词频 / 评分分布 / 情感极性 / 趋势曲线；右侧维度固定、时间衰减、样本校正、闭环留痕；结论条给出主线

#### Slide 05 - 五环节链路

- **Audience move**: 以为系统是一次性分析 → 理解是一条可单独重跑的链路
- **Relationships**: 五张流程卡横向推进，第三张加重描边标出核心环节
- **Composition**: 五张流程卡横排，第三张（质量指数）加重描边；底部虚线回写
- **Title**: 从评论到整改，是一条五环节链路
- **Core message**: 每环节输出结构化结果，可独立重跑
- **Content**: 数据接入 / 评论挖掘 / 质量指数 / 分级预警 / 处置留痕；回写复评；算法独立进程的两点理由

#### Slide 06 - 范围与取舍

- **Audience move**: 怀疑范围失控 → 认可先划边界的做法
- **Relationships**: 左右两栏对照，中线分隔，一侧为结果，另一侧为解释或动作
- **Composition**: 左右分栏，左为本期交付（五个模块 + 条数），右为明确不做（六项 + 理由）
- **Title**: 四人八周，先划定不做什么
- **Core message**: 模块 8→5、需求 42→21
- **Content**: M1—M5 及条数；六项裁剪理由（工单、复评、报表中心、细粒度权限、移动端与采集器、多平台接入）

### Part 3: 需求与方案

#### Slide 07 - 需求来源

- **Audience move**: 认为需求靠拍脑袋 → 看到三条独立线索交叉
- **Relationships**: 三栏等宽并列，栏内自上而下为标记、判断与说明
- **Composition**: 三栏，栏顶发丝线，下方 12 / 5 / 4 条来源计数
- **Title**: 需求来自三条独立线索的交叉验证
- **Core message**: 文献定框架、数据定可行性、场景定优先级
- **Content**: 文献与标准 12 条、数据探查 5 条、场景推演 4 条；交叉结果写入 21 条需求

#### Slide 08 - 需求清单

- **Audience move**: 想知道需求如何组织 → 看到编号连续、粒度一致的五个模块
- **Relationships**: 单表自上而下推进，列宽固定，数值右对齐
- **Composition**: 单表四列（模块 / 职责 / 需求编号 / 条数），条数右对齐
- **Title**: 21 条功能需求，分布于五个模块
- **Core message**: 一条需求对应一个可演示的动作
- **Content**: FR-01—FR-21 的分段与条数；必做 18、可选 3；追踪矩阵一行一痛点一验收

#### Slide 09 - 角色与用例

- **Audience move**: 不清楚谁在用 → 三类使用者与十一个用例
- **Relationships**: 判断在左上、证据在右下，同页信息按一条主线排列
- **Composition**: 左侧三行角色（名称 + 职责），右侧十一项用例清单
- **Title**: 三类使用者，十一个用例
- **Core message**: 系统不做无人值守的自动决策
- **Content**: 质量管理员、数据分析师、定时任务；11 个用例名称；结论条说明人机边界

#### Slide 10 - 四层架构

- **Audience move**: 想知道技术选型理由 → 看到按变更频率分层
- **Relationships**: 四行分层自上而下，越靠下越稳定
- **Composition**: 四行分层，左为层名色块，中为组件，右为技术栈
- **Title**: 四层架构，算法独立进程
- **Core message**: 越靠下越稳定，越靠上越常改
- **Content**: 展示层 Vue 3、服务层 Spring Boot 3、算法层 FastAPI、数据层 MySQL 8

#### Slide 11 - 数据流

- **Audience move**: 关心数据如何流动 → 三过程三存储
- **Relationships**: 判断在左上、证据在右下，同页信息按一条主线排列
- **Composition**: 上层三个过程框，竖向下连三个存储框，横线上标注“结构化数据”
- **Title**: 三个过程，三个存储
- **Core message**: 单写、经过程转发，是可复现的前提
- **Content**: P1 采集治理 / P2 挖掘分析 / P3 指数预警；D1—D3；两个外部实体

#### Slide 12 - 数据模型

- **Audience move**: 关心数据能否追溯 → 11 张表与参数版本
- **Relationships**: 左右两栏对照，中线分隔，一侧为结果，另一侧为解释或动作
- **Composition**: 上方四实体链（1:N），下方左右两栏：表清单、参数版本说明
- **Title**: 十一张表，三个核心实体
- **Core message**: 指数带参数版本，历史才可比
- **Content**: 主数据 4 张、评论与分析 3 张、指标与闭环 4 张；param_version 落在每行

#### Slide 13 - 非功能指标

- **Audience move**: 怀疑指标是自说自话 → 看到目标、实测与测量条件
- **Relationships**: 两张同构表左右并列，方便横向比对
- **Composition**: 左右两张四列表（性能 6 条、算法 4 条），数值右对齐；底部两条结论
- **Title**: 每一项非功能指标都写明测量条件
- **Core message**: 无条件不构成指标
- **Content**: 画像 22 ms、驾驶舱 9 ms、批算 372 s、导入 1,640 条/秒；F1 0.943、P 0.721、R 0.720、方面情感 0.608

### Part 4: 关键实现

#### Slide 14 - 三套数据

- **Audience move**: 以为数据随便找的 → 看到训练 / 演示 / 对照的分工
- **Relationships**: 三栏等宽并列，栏内自上而下为标记、判断、字段与标签，三栏的「字段／标签」小标题水平对齐
- **Composition**: 三栏，栏内为标签、数据集名、规模、用途、字段清单、标签体系；底部一条结论条交代评测标签
- **Title**: 三套数据，各司其职
- **Core message**: 可训练未必可演示，可演示未必可评测
- **Content**: online_shopping_10_cats（cat·label·review；61,573 训练 / 1,000 留出）、yf_amazon（productId·comment·rating·timestamp，入库 content_raw·review_time·rating；无人工标签）、ChnSentiCorp（label·text；去重后 2,192 条）；评测标签 300 条金标 / 410 方面 / 31 特性归六维

#### Slide 15 - 字段字典

- **Audience move**: 只看到字段名，不知道里面装什么、从哪来 → 逐列看到取值与来源
- **Relationships**: 七行按「源表 4 列 / 派生 3 列」两段分组，字段、取值、来源三列严格对齐
- **Composition**: 三列表（字段 / 取值与含义 / 来源），上段四条原始列用主色、下段三条派生列用强调色；行列之间以发丝线分隔
- **Title**: 三个字段是算出来的
- **Core message**: 派生列不是源表原值，是分析管线的输出
- **Content**: productId（编号→product_id，在监 1,120 个）、comment（→content_raw，截断 2,000 字）、rating（1–5 星，不作标签）、timestamp（→review_time）；sentiment（−1/0/1 三级，TF-IDF + 线性 SVM）、aspects_json（六维 31 特性，含 polarity 与 strength，词表 + 弱监督分类器）、fake_prob（0–1，五条规则加权封顶）

#### Slide 16 - 时间归一化

- **Audience move**: 不知道 12 年跨度如何处理 → 三种方案与判定
- **Relationships**: 三行方案纵向对比，右侧给出判定
- **Composition**: 三行方案，左名称、中说明、右判定（不可用 / 采用）
- **Title**: 直接平移会保留十二年跨度
- **Core message**: 加权分位归一化是唯一可用方案
- **Content**: 直接平移、线性压缩、加权分位归一化；归一化只改时间不改顺序

#### Slide 17 - 模型分工

- **Audience move**: 看到一个模型竟有两套指标 → 明白这是两个模型
- **Relationships**: 左右两列同构对照，七行一一对应
- **Composition**: 三列表（行标签 / 方面识别模型 / 情感分类模型）＋ 底部结论条
- **Title**: 两个模型：一个定维度，一个定极性
- **Core message**: 两个模型独立训练、独立评测；方面定维度，情感定评论正负与可信度，指数里按样本权重汇合
- **Content**: 七行对照——回答的问题、训练数据、方法、输出、指标、落到字段、实际用途（方面模型定特性与六维归属；情感模型判正负，供差评率与星级背离）；F1 0.685（特性级）对 0.943（二分类）
- **Lead**: 同一条评论过两个模型：一个给维度、一个给正负；分工不同，下面逐项对照

#### Slide 18 - 指数公式

- **Audience move**: 想知道分数怎么来的 → 四步公式
- **Relationships**: 四行公式纵向排列，步骤名与公式左右呼应
- **Composition**: 四行公式，左步骤名、中公式（衬线）、下注释
- **Title**: 四个步骤，得到一个 0—100 的分数
- **Core message**: 可手算、可复现
- **Content**: 维度得分（v_i 为该评论在此维度的强度，窗口分与整句分按 0.65 / 0.35 融合后取 tanh；同维度多特性取均值；c_i 时间衰减，半衰期 90 天；p_i 为该评论刷评概率，越高权重越低）、映射 0—1、贝叶斯收缩、加权合成；六项权重

#### Slide 19 - 转折点

- **Audience move**: 以为指标一亮就成 → 看到首轮“全都报警”，并看清它是怎么被修好的
- **Relationships**: 左栏「两条主因＋一条可复核证据＋两条背景」给出因果，右栏六项改动给出动作与文件位置，底部结论条给出四段式结果
- **Composition**: 左栏「主因（零值计入、收缩过强）＋复核实证＋背景与流程」，右栏「六项改动 / 位置 / 依据」三列表；底部两行结论条
- **Title**: 把 99.8% 的预警压回 31.2%
- **Core message**: 分数被压回先验，不是覆盖率低——零值计入与收缩过强才是主因
- **Content**: 主因两条——命中里 18.0% 强度为 0 却被当作中性计入均值；m=30、先验 0.55 使单维先验权重过半，全员齐亮（m 30→10 时 QI 极差 5.2→11.4，可复核）。背景两条（非主因）——20.4% 评论无任何方面命中，只让证据更稀，不足以把 1,120 个商品压到 55—59；预计算中断，analysis 仅 28,193/125,720=22%，剧本 3、5 漏标。六项改动（0 强度剔除、m 30→10 与自适应、强度连续化、阈值重标、R3/R4 门槛、补齐预计算）；1,118 → 241 → 325 → 349，红色 1,055 → 130（11.6%），橙 165、黄 54

#### Slide 20 - 召回上限

- **Audience move**: 以为调参就能提召回 → 看到词表能力上限
- **Relationships**: 单条分段条形横向展开，段长即占比
- **Composition**: 一条分段条形（187 / 49 / 174），下方三类说明
- **Title**: 词表方案的召回上限为 45.6%
- **Core message**: 78% 的无证据方面超出词表能力
- **Content**: A 类 49、B 类 174、上限 0.456、补全 A 类到 0.576

#### Slide 21 - 方案对比

- **Audience move**: 不知为何选弱监督 → 看到五种方案的差距
- **Relationships**: 五行条形纵向排列，条形长度即差距
- **Composition**: 五行条形对比，右端为 F1 数值与一句评语
- **Title**: 方面识别：五种方案，一种上线
- **Core message**: 词表 ∪ 弱监督模型是性价比最优
- **Content**: 0.557 / 0.589 / 0.568 / 0.449 / 0.685；3,000 条弱标注约 2 元；召回 0.454→0.720
- **Lead**: 两行——① 评测按方面实例计：预测与金标同码记 TP、多报记 FP、漏报记 FN，300 条统一累加；② 这是多标签集合匹配，没有“正确预测为负”的位置，也就没有 TN

#### Slide 22 - 情感分析

- **Audience move**: 看到 0.943 就以为是三分类 → 理解口径
- **Relationships**: 判断在左上、证据在右下，同页信息按一条主线排列
- **Composition**: 左侧二分类混淆矩阵与 F1，右侧三分类说明
- **Title**: 情感分类：二分类 0.943，三分类不作宣称
- **Core message**: 如实呈现输出，验收只认二分类
- **Content**: 475 / 31 / 26 / 468（与 docs/metrics.json 的 confusion_matrix 一致）；macro-F1 0.943；缺中性金标，三分类宏平均 0.629 不可复现

#### Slide 23 - 预警规则

- **Audience move**: 想知道预警怎么定 → 五条规则与三级阈值
- **Relationships**: 单表自上而下推进，列宽固定，数值右对齐；末列标时间轴
- **Composition**: 单表五列（规则 / 条件 / 阈值 / 方向 / 时间轴），底部三条结论
- **Title**: 五条规则，红橙黄三级
- **Core message**: 合并与抑制保证不重复、不放大噪声
- **Content**: R1—R5，阈值列按黄→橙→红由轻到重排列（R1／R2 只有红橙两级，与 AlertService 的 lower 分支一致）；时间轴列区分两套时钟——R1／R2／R5 按自然月（R5 为环比），R3／R4 按 7 日与 28 日滚动窗口，以最新一期指数的期终日期为终点；MULTI 合并取最高级；7 天抑制窗口；全量重算后重复执行不新增条目

#### Slide 24 - 处置留痕

- **Audience move**: 关心预警之后做什么 → 三个处置动作与留痕
- **Relationships**: 四状态横向排列，自待处置分出三条处置路径
- **Composition**: 上方四状态与分叉箭头，下方三条说明，底部结论条
- **Title**: 每条预警均由人工签署处置意见
- **Core message**: 留痕的价值在于可追责
- **Content**: 确认 / 忽略 / 标记已处理；保留 180 天；本期不做工单与复评的原因

#### Slide 25 - 性能优化

- **Audience move**: 怀疑性能靠硬件堆 → 看到五次改动的量化路径
- **Relationships**: 五行步骤纵向排列，耗时与做法同排对照
- **Composition**: 五行步骤，左步骤名、中耗时、右做法
- **Title**: 五次改动，耗时降至五十分之一
- **Core message**: 先测量再改，改一处验一处
- **Content**: 452.6 → 174.8 → 30.1 → 21.9 → 8.6 ms（旁路 40.8）；52 倍；保留 refresh 对账

### Part 5: 系统实现

#### Slide 26 - 挖掘任务页

- **Audience move**: 只在文档里见过系统 → 看到真实界面
- **Relationships**: 左图右注：一幅界面配四条编号注解，编号与图中区块一一对应
- **Composition**: 左侧整幅截图（700×340），右侧四条编号注解
- **Title**: 挖掘任务页：一次任务，一份参数与结果
- **Core message**: 数据接入与参数在同一屏闭环
- **Content**: 数据接入、任务参数、参数落库、任务入口四条注解

#### Slide 27 - 商品画像页

- **Audience move**: 怀疑指数不可解释 → 看到指数可追到原文
- **Relationships**: 左图右注：一幅界面配四条编号注解，编号与图中区块一一对应
- **Composition**: 左侧竖幅截图（512×391），右侧四条编号注解
- **Title**: 商品画像：从指数一路追溯到原文
- **Core message**: 每个扣分都能追到一句话
- **Content**: 指数与等级 6.9（极差）、六维雷达双序列、情感分布 16.67 / 83.33、评论证据

#### Slide 28 - 预警与处置页

- **Audience move**: 想看处置是否可操作 → 看到列表与动作
- **Relationships**: 左图右注：一幅界面配四条编号注解，编号与图中区块一一对应
- **Composition**: 左侧截图（660×376），右侧四条编号注解
- **Title**: 预警与处置：分级列表与处置入口
- **Core message**: 一条预警在一行内完成核查与处置
- **Content**: 筛选条件、级别色标、规则证据、处置动作

#### Slide 29 - 驾驶舱

- **Audience move**: 想知道整体水平怎么看 → 四个数字对应四个动作
- **Relationships**: 左图右注：整幅界面截图配四条编号注解，编号与图中区块一一对应
- **Composition**: 左侧整幅截图（720×417），右侧四条编号注解
- **Title**: 驾驶舱：四个数字对应四个动作
- **Core message**: 一屏回答管多少、好不好、差在哪、是否处置
- **Content**: 在监 1,120、平均 65.8（较上期 +0.32）、p10—p90 分位带、待处置 349（占在监 31.2%）

### Part 6: 验证

#### Slide 30 - 验收结果

- **Audience move**: 想知道是否真的达标 → 十一条逐项对照
- **Relationships**: 单表自上而下推进，行高一致，未达项以暖橙标出
- **Composition**: 11 行表（编号 / 验收项 / 通过标准 / 实测），末行橙色标注未达
- **Title**: 十一条验收项，八条达标
- **Core message**: 达标与未达成都写清楚
- **Content**: AC-01—AC-08 通过；NFR-07 0.943；NFR-08/09 0.721/0.720；NFR-10 0.608 未达

#### Slide 31 - 标注一致性

- **Audience move**: 怀疑金标质量 → 看到双标与仲裁过程
- **Relationships**: 四步流程横向推进，下方以一致性系数收束
- **Composition**: 上方四步流程，左中为 Kappa 大数字（56px），下方三条说明
- **Title**: 双人标注一致性：Kappa 0.757
- **Core message**: 标注质量本身可被检验
- **Content**: 首轮 0.698 → 重标达标；300 条 / 410 方面；33 行双标、96.1% 一致；规范 v2 五条规则

#### Slide 32 - 误报与漏报

- **Audience move**: 想知道错误长什么样 → 六条真实例句
- **Relationships**: 左右两栏对照，中线分隔，一侧为结果，另一侧为解释或动作
- **Composition**: 左右分栏（误报 / 漏报），各三条例句 + 一句成因
- **Title**: 误报源于词歧义，漏报源于表达迂回
- **Core message**: 词表修歧义，模型补表达
- **Content**: “这本书很好看”“值得一读”“质量不错”；“用了一周就充不进电”等；已做的两条修正

#### Slide 33 - 注入场景

- **Audience move**: 怀疑演示可复现 → 五个剧本每次都命中
- **Relationships**: 单表自上而下推进，列宽固定，末列给出结论
- **Composition**: 单表五列（剧本 / 类型 / 注入手法 / 设计靶心 / 实际命中），表下 16px 脚注说明两列差异
- **Title**: 五组可复现的注入场景
- **Core message**: 每次重灌都重跑一遍；靶心是设计意图，实际命中以系统 MULTI 明细为准
- **Content**: S-01 R1 → 实际 R1·R2·R4；S-02 R3 → R1—R5；S-03 R4 → R4；S-04 R3/R4 → R1—R5；S-05 R4 → R4；全部 level 3（红色）。脚注：靶心指该剧本要验证的规则，其余条目由注入量连带触发，系统合并为一条 MULTI

### Part 7: 工程与交付

#### Slide 34 - 容器部署

- **Audience move**: 担心换机跑不起来 → 一条命令四容器
- **Relationships**: 容器拓扑居中，左右两侧说明块夹持
- **Composition**: 中部容器拓扑（web / backend / algo / mysql），左右两侧说明块
- **Title**: 容器化部署：一条命令启动四容器
- **Core message**: 按健康检查顺序启动，三步交接
- **Content**: docker compose up -d；三处国内镜像本地化（Maven 97 s、PyPI 225 KB/s、node 46 s）；678.6 MB + 9.1 MB

#### Slide 35 - 幂等重灌

- **Audience move**: 怀疑数字是“跑出来的” → 两次重灌完全一致
- **Relationships**: 三列对照，两次数值并列，差异一眼可判
- **Composition**: 三列对照表（指标 / 第一次 / 第二次），下方两条说明
- **Title**: 两次清库重灌，得到同一组数字
- **Core message**: 扫描改全量重算，结果与执行次数无关
- **Content**: 125,720 / 1,120 / 349 / 65.2 / 5-5；镜像内 class 可校验

#### Slide 36 - 交付物

- **Audience move**: 想知道交付了什么 → 四类清单
- **Relationships**: 四象限并列，各自独立成组
- **Composition**: 2×2 四象限，每格标题 + 三条
- **Title**: 四类交付物：文档、代码、数据、镜像
- **Core message**: 文档、代码、数据、镜像四件齐备
- **Content**: 说明书 33 页（29 表 9 图）、实现方案 15 节、5 组实验；103 个文件；12.6 万条 + 300 金标 + 3,000 弱标注；678.6 MB 镜像

### Part 8: 结论

#### Slide 37 - 结论与分工

- **Audience move**: 收束 → 记住三点达成、三点局限与分工
- **Relationships**: 左右两栏对照，中线分隔，一侧为结果，另一侧为解释或动作
- **Composition**: 左右分栏，左为已达成与尚存局限，右为分工与致谢
- **Title**: 证明了度量可行，也如实列出三处局限
- **Core message**: 可用的度量 + 可复现的系统 + 明确的边界
- **Content**: 指数可用、方面可用、工程可用；中性金标缺失、长尾 174 个、单机部署；四人分工；谢谢

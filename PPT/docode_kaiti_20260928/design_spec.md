<!-- ppt-master-schema: design-spec/v1 -->
# docode_kaiti - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | docode_kaiti（走出黑箱：神经符号规划与可验证的 LLM 智能体 · 开题汇报） |
| Canvas Format | PPT 16:9 (ppt169), 1280 × 720 |
| Page Count | 18（正文 11 页 + 致谢 1 页 + 参考文献 1 页 + 附录 5 页） |
| Primary Language | zh-CN |
| Target Audience | NLP 课程任课老师与同学，熟悉 NLP/LLM，多数未接触自动规划与 PDDL |
| Communication Intent | 6 分钟内讲清题目十三的研究问题与定位、相关工作的空白、已有实验的初步结论、结题前计划；通过开题评审；语言书面规范，术语首次出现时释义 |
| Desired Audience Outcome | 听众记住三点：翻译成 PDDL 是瓶颈；语法约束只保格式不保语义；不看标准答案的符号验证能发现大部分剩余错误，并可决定何时推理；老师认可问题与计划可行 |
| Core Message / Ask / Action | 语法引导解码保证语法正确但不保证语义完备；符号系统更合适的介入位置是生成后验证，并由验证器决定模型何时推理 |
| Delivery Context | 现场讲解的课堂开题汇报，限时 6 分钟，汇报人用自己的 Mac 放映；有问答环节，需要备用页 |
| Artifact Afterlife | 开题材料存档，作为结题的基础 |
| Reading Mode | balanced |
| Content Strategy | balanced default（content_divergence 未填写）；事实全部来自 sources/research_brief.md 与 papers/README.md |
| Design Style | 方向 A「学报版式」：白底、红色页眉细线与校名标识、标题下固定位置的结论句、原生图表 |
| AI Image Acquisition Path | not applicable（不使用 AI 图片） |
| Generation Mode | continuous |
| Spec Refinement | disabled |
| Speaker Notes | enabled — final Stage-2 proactive policy（用户确认：逐页讲稿并标注秒数） |
| Custom Animations | disabled — final Stage-2 proactive policy |
| Narration Audio | disabled — workflow default |
| Created Date | 2026-09-28 |

- **Template Application**: academic-research 风格只提供论证方法与视觉纪律，不提供版式原型，全部页面为平面自由设计。沿用：问题 → 进展 → 方法 → 结果 → 解释 的顺序；标题写成结论句，每页一个结论；图表与其支撑的结论同页；局限单独成页；附录页允许高密度。人大识别（校名标识、人大红、金、玉兰线描）只在封面、致谢页和内容页页眉的小校名标识中出现，内容页不重复装饰。

## II. Canvas Specification

| Property | Value |
| --- | --- |
| Format | PPT 16:9 |
| Dimensions | 1280 × 720 |
| viewBox | `0 0 1280 720` |
| Margins | 左右 64，顶部页眉区 0–96，底部页脚区 684–720 |
| Content Area | x 64–1216，y 112–668 |

## III. Visual Theme

### Theme Style

- **Mode**: custom
- **Mode References**: instructional, pyramid
- **Mode Behavior**: 按研究汇报的建构顺序推进——背景与问题、相关工作、研究设计、三个发现、结论、局限与计划、致谢；三个发现依次对应第 4 页提出的三个子问题（解码时约束、生成后验证、按需推理），使听众全程只跟踪一条线。每页标题是可被图表核对的结论句，结论先于细节；结果页先给结论，再用图表与数字支撑，最后给出边界或例外。观察、推断与计划在措辞上严格区分，阴性结果如实呈现。
- **Visual style**: custom
- **Visual Style References**: swiss-minimal, editorial
- **Visual Style Behavior**: 以 swiss-minimal 的精确网格和留白为骨架：内容区左右 64 px 边距，12 列网格，结论句位置固定在标题下方；装饰近乎为零，只用发丝线、细分隔线和极少量的色块。以 editorial 的期刊层级为补充：页眉一条人大红细线加小号校名标识，栏目小标（如「发现一 · 解码时约束」）用小号字与字距，正文与注释之间用细线和字号区分，引用与出处以脚注形式写在页面底部。卡片只在确需分组时使用，直角或 4 px 小圆角、无阴影；图表为扁平原生图表，不用渐变和立体效果。封面与致谢页是唯一使用玉兰线描的页面。
- **Theme**: 中国人民大学学术汇报：人大红为识别色，深蓝与金只承担数据编码
- **Tone**: 审慎、清晰、书面规范；像一篇期刊论文的版面

### Color Scheme

| Role | HEX | Purpose |
| --- | --- | --- |
| Background | #FFFFFF | 内容页底色 |
| Secondary background | #F6F3EE | 分组面板、侧栏、表头底色 |
| Primary | #9A0001 | 人大红：页眉细线、栏目小标、关键强调；数据编码中代表「验证与按需推理」 |
| Accent | #063771 | 深蓝：二级标题、流程节点；数据编码中代表「解码时约束 / 形式错误」 |
| Secondary accent | #CEAB6E | 金：封面线描、细装饰；数据编码中代表「推理」；不用作白底上的文字色 |
| Body text | #1F2329 | 正文 |
| Secondary text | #5F6670 | 注释、图注、脚注 |
| Divider | #D9D4CC | 分隔线、表格线、发丝线 |
| Baseline data | #8E949C | 数据编码：直接生成（无约束 / 无推理）的基线 |
| Muted data | #D5D8DC | 数据编码：截断等次要类别、网格线 |
| Gold text | #86662A | 必须用金色系文字时（如「推理」图例文字）的深金，保证白底对比度 |

- **Encoding rule**: 同一实体在所有图表中颜色固定——直接生成 = Baseline data；解码时约束 / 形式错误 = Accent；推理 = Secondary accent；验证、按需推理 / 形式合规但语义错误（验证器负责的错误）= Primary；语义等价（正确）= Body text 的深墨色。

## IV. Typography System

### Font Plan

| Role | Character (Reference) | Primary | English if non-English | Fallback tail |
| --- | --- | --- | --- | --- |
| Title | 清晰无衬线，半粗 | PingFang SC | Helvetica Neue | sans-serif |
| Body | 中性无衬线 | PingFang SC | Helvetica Neue | sans-serif |
| Display | 宋体，书卷气，仅封面与结论页标题 | Songti SC | Times New Roman | serif |
| Code | 等宽，PDDL 代码片段 | Menlo | Menlo | monospace |

- **Delivery target**: 汇报人自己的 Mac（用户明确的放映设备），PingFang SC / Songti SC / Helvetica Neue / Menlo 均为 macOS 自带；在 Windows 电脑上打开会被替换。
- **Title stack**: "PingFang SC", "Helvetica Neue", sans-serif
- **Body stack**: "PingFang SC", "Helvetica Neue", sans-serif
- **Display stack**: "Songti SC", "Times New Roman", serif
- **Code stack**: Menlo, monospace
- **Role rationale**: Display 让封面与结论页带宋体的学术书卷气；Code 让 PDDL 片段与正文清楚区分。

### Font Size Hierarchy

| Purpose | Anchor Size (px) |
| --- | ---: |
| Body | 24 |
| Title | 36 |
| Cover title | 56 |
| Subtitle | 28 |
| Lead | 26 |
| Hero number | 72 |
| Annotation | 18 |
| Code | 18 |
| Kicker | 16 |
| Footnote | 14 |

## V. Layout Principles

### Deck-wide Direction

- **Hierarchy direction**: 自上而下——栏目小标 → 结论句标题 → 一句导语 → 图表或主体 → 页脚出处；左右分栏时左侧为主证据、右侧为解读与边界。
- **Composition tendency**: 每页一个主视觉（流程、主数字、图表或表格），解读紧贴其旁；多栏只用于真正的并列比较（第 4 页三条路线、第 5 页三个研究问题）。
- **Cross-page continuity**: 页眉（红色细线 + 小号校名标识 + 右侧页码/栏目）在内容页固定不变；三个子问题的图标与颜色从第 4 页起反复出现在第 5、6、7、8、9、11 页，作为贯穿全场的定位标记；附录页页眉栏目标「附录」。
- **Spacing posture**: 正文页适度留白；第 4、5 页与附录页较密但保持网格。
- **Spacing anchors**: page margin 64 px；block gap 24 px；column gutter 32 px；corner radius 4 px；body leading 1.5

## VI. Icon Usage Specification

- **Primary bundled library**: tabler-outline
- **Stroke Width**: 2

| Icon Path | Suitable Scenarios |
| --- | --- |
| icons/tabler-outline/filter.svg | 解码时约束 |
| icons/tabler-outline/list-check.svg | 生成后验证 |
| icons/tabler-outline/arrows-split-2.svg | 按需推理 |

## VII. Visualization Reference List

| Page | Family | Template | Usage |
| --- | --- | --- | --- |
| P06 | table | record_table | 约束层级 L0–L4：每行一个层级，列为解码时允许的输出与由构造保证的性质 |
| P07 | chart | stacked_bar_chart | 5 个模型无约束输出的构成（语义等价 / 形式错误 / 形式合规但语义错误 / 截断） |
| P08 | chart | horizontal_bar_chart | 4 个模型中被验证器发现的错误比例 |
| P09 | chart | column_chart | 27B 三种做法的语义等价率 |
| P14 | chart | column_chart | 朴素切分导致的失控截断率随模型规模的变化 |
| P15 | table | comparison_matrix | 4 个模型 × 3 种做法的语义等价题数 |
| P16 | table | metric_table | 8 个设置的按需推理结果 |
| P18 | table | record_table | 统计方法与实验细节 |

## VIII. Image Resource List

| Filename | Dimensions | Ratio | Purpose | Type | Image pattern | Crop Policy | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ruc_magnolia_red.jpg | 2114x1592 | 1.33 | 封面与致谢页整版底图（人大红底、金色玉兰线描，左上与右下两处花枝） | Background | 整版铺底，裁切为 16:9 时保留左上花朵与右下花枝，文字放在中部偏左的空白红底上 | adaptive | user | Existing | 人大模板提取素材，已去除非人大元素 | none | local |
| ruc_logo_white.png | 315x78 | 4.04 | 封面与致谢页上的白色校名标识 | Logo | 封面顶部小号放置，完整显示 | no-crop | user | Existing | 校徽 + 中国人民大学 + RENMIN UNIVERSITY OF CHINA，已裁去学院字样 | none | local |
| ruc_logo_red.png | 315x78 | 4.04 | 内容页页眉的红色校名标识 | Logo | 页眉左侧小号放置（高约 30 px），完整显示 | no-crop | user | Existing | 同上，红色版本 | none | local |

## IX. Content Outline

### Part 1: 背景、问题与定位

#### Slide 01 - 封面

- **Audience move**: 不了解选题 → 知道这是题目十三、研究对象是自然语言到 PDDL 的翻译、路径是从语法约束走向语义验证
- **Relationships**: 题目原文 parent 主标题；主标题中「语法约束」与「语义验证」contrast
- **Cover impact**: 主标题「走出黑箱」直扣题目英文原题 Beyond the Black Box；composition 为整版玉兰红底，文字块位于中部偏左空白处，白色校名标识在顶部
- **Composition**: 整版红底图；小号题目原文 → 两行宋体主标题 → 副标题 → 细金线 → 汇报人信息
- **Title**: 自然语言到 PDDL 的鲁棒翻译：从语法约束到语义验证
- **Core message**: 本汇报面向题目的全局——用神经符号方法构建可验证的 LLM 规划智能体，本次重点汇报第一环（鲁棒翻译）的检验结果
- **Content**:
  - 顶部小字：题目十三 · Beyond the Black Box: Neuro-Symbolic Planning as the Path to Explainable and Verifiable LLM Agents
  - 主标题（两行）：走出黑箱 / 神经符号规划与可验证的 LLM 智能体
  - 副标题：自然语言规划问题的生成、验证与执行 · 开题汇报
  - 汇报人：徐宇航 · 2026 年 10 月 13 日 · 项目代号 DoCoDe
- **Images**: ruc_magnolia_red.jpg 整版；ruc_logo_white.png 顶部

#### Slide 02 - 背景：什么是神经符号规划

- **Audience move**: 不了解自动规划 → 知道自动规划要解决什么问题，理解为什么要把大模型与符号规划器结合
- **Relationships**: 只用大模型 contrast 只用符号规划器（各自能做到与做不到）；二者 link 神经符号规划（分工结合）；神经符号规划 link 下一页的流程示例
- **Composition**: 标题下先给拆词通栏（左缘红蓝双色竖条，神经红、符号蓝）；其下「自动规划」定义带；三栏对照，栏顶色条与前两栏的关键词按红/蓝编码，第三栏红蓝拼接色条加深色描边；底部一句过渡
- **Title**: 神经符号规划：用大模型理解任务，用规划器求出可核查的计划
- **Core message**: 大模型能读懂任务但计划不可靠，规划器计划可核查但读不懂自然语言；神经符号规划让二者分工
- **Content**:
  - 拆词通栏：神经 ＝ 神经网络（大模型），从大量文本中学会理解语言（人大红）· 符号 ＝ 符号系统（规划器），按明确规则搜索推理、每一步可机械核对（深蓝）· 神经符号规划 ＝ 两者结合：大模型负责理解，符号系统负责求解与核查
  - 自动规划：已知每个动作的前提与效果、当前状态和目标，找出一串从当前状态到达目标的动作
  - 只用「神经」· 能做到：直接读懂自然语言任务；做不到：直接生成的动作序列不保证每步可执行，也难以核查（Kambhampati 等，ICML 2024）
  - 只用「符号」· 能做到：系统搜索，计划的每一步都能按动作定义核对；做不到：只接受 PDDL 这类形式语言，读不懂自然语言
  - 「神经 + 符号」· 分工：大模型把自然语言任务写成 PDDL（即形式化），规划器负责求解；结果：计划既来自自然语言，又可解释、可验证，这正是题目十三的出发点
  - 过渡：下一页以积木世界为例，看这条流程如何运行；本项目研究其中「形式化」这一步
- **Fact IDs**: research_brief §1、§2、§4；papers/README.md C2

#### Slide 03 - 背景：积木世界示例

- **Audience move**: 不了解自动规划 → 理解大模型与规划器如何分工，知道本项目研究的是「形式化」这一步
- **Relationships**: order：自然语言任务描述 → 大语言模型（形式化）→ PDDL 问题文件 → 符号规划器 → 动作序列；domain 文件 link 符号规划器；积木世界示例 membership 该流程的每一环
- **Composition**: 上半部为横向流程，「形式化」一环用人大红高亮；下半部为积木世界示例（自然语言 → PDDL 代码 → 计划）；底部一行术语释义
- **Title**: 以积木世界为例：大模型负责形式化，规划器负责求解
- **Core message**: 本项目研究的是由大语言模型把自然语言任务写成 PDDL 问题文件的形式化环节
- **Content**:
  - 导语：本项目研究其中的形式化环节——由大语言模型把自然语言任务描述写成 PDDL 问题文件。
  - 流程：自然语言任务描述 → 大语言模型（形式化）→ PDDL 问题文件 → 符号规划器（读入 domain 文件）→ 动作序列，每一步都可依据 domain 机械核对
  - 示例（积木世界）：「桌上有三块积木 a、b、c，机械臂空闲。目标：将 a 置于 b 之上。」
  - 代码：(:objects a b c) / (:init (on-table a) (on-table b) (on-table c) (clear a) (clear b) (clear c) (arm-empty)) / (:goal (on a b))
  - 规划器输出：pickup a · stack a b
  - 术语：PDDL（Planning Domain Definition Language）：自动规划领域的标准形式语言 · domain 文件：定义动作及其前提与效果 · problem 文件：声明对象、初始状态与目标

#### Slide 04 - 问题：形式化是瓶颈

- **Audience move**: 以为大模型写出合法 PDDL 就够了 → 从 96% 对 25% 的落差接受「语法合法不等于语义正确」，并理解研究问题由创新点 1 的思路直接引出
- **Relationships**: 三个创新点 membership 题目十三；96% 与 25% contrast；创新点 1 的假设 link 研究问题；研究问题 parent 三个子问题；三个子问题 order（约束 → 验证 → 用验证决定何时推理）
- **Composition**: 标题下三张创新点卡片（名词 + 一句解释，解释取自题目原文）；左侧为 Planetarium 介绍与两个主数字（96% 深蓝、25% 人大红）；右侧为创新点 1 思路的三行平实说明、两行研究问题与三个子问题（图标 + 一句问题，① 下带一行解码小字释义）
- **Title**: 大模型写出的 PDDL：语法合法，语义大多不正确
- **Core message**: GPT-4o 的输出 96% 语法合法，但只有 25% 语义正确；创新点 1 假设语法约束能带来语义完备，此前仅有一项结果反常的实测，还没有系统结论
- **Content**:
  - 三张创新点卡片（解释取自题目原文）：创新点 1 自然语言到 PDDL 的鲁棒翻译——大模型与语法引导解码结合，保证生成的规划问题语法正确且语义完备 · 创新点 2 混合规划循环——计划–执行–重规划，执行失败时由大模型诊断语义冲突、规划器重新计算 · 创新点 3 可验证的信任底座——利用符号规划器的确定性，为决策提供可审计的逻辑证明
  - Planetarium（Zuo et al., NAACL 2025）专门评测自然语言到 PDDL 的翻译：把生成的问题文件与标准答案各自转换为图，以图同构判定二者是否语义等价
  - 主数字：GPT-4o · 96% 语法合法、可被规划器解析 · 25% 与标准答案语义等价
  - 创新点 1 的思路：让模型每一步只能写语法允许的内容，希望写出的 PDDL 既格式正确，又内容正确。格式能由约束直接保证；内容是否也正确，此前仅有一项结果反常的实测（Kagitha et al. 2025，第 5 页），还没有系统结论
  - 研究问题：语法约束能否带来语义正确？若不能，剩下的错误如何发现、如何处理？
  - ① 解码时约束能消除哪一类错误？
    - 小字释义：模型逐个 token 写出答案；约束解码在每一步屏蔽语法不允许的 token，只从合法的 token 中选
  - ② 剩下的错误，能否不看标准答案就查出来？
  - ③ 能否用验证结果决定何时推理，且不改错原本正确的答案？（按需推理；不称为本项目首创，相关工作见第 9 页与参考文献）
- **Visualization**: 两个主数字为页面级数值强调，不作图表
- **Fact IDs**: research_brief §1、§3

#### Slide 05 - 相关工作

- **Audience move**: 不了解相关文献 → 知道三条路线各自做到了哪一步、各缺什么，并看到本项目的位置
- **Relationships**: 三条路线（形式化管线、解码时约束、生成后验证与修复）membership 相关工作；每条路线内「进展」与「空白」contrast；三条空白 link 本项目定位
- **Composition**: 三等宽栏（顶色条深墨/深蓝/人大红），中栏、右栏路线名前带对应图标；每栏上段「进展」、下段「空白」浅底面板，面板底部一行红色「→ 子问题」标记把空白与研究问题相连；引用压到最少（人名与完整题名进参考文献页）
- **Title**: 相关工作：三条路线各有方法，关键问题仍空着
- **Core message**: 三条路线都留下了空白：约束解码在 PDDL 上何时有效未知，不看答案的验证能做什么未被系统研究
- **Content**:
  - 形式化管线 · 进展：整条管线的原型已经建立——大模型把任务写成 PDDL、交由规划器求解（LLM+P，2023）；Planetarium（2025）确认瓶颈在形式化这一环
  - 形式化管线 · 空白：Huang 等（ACL 2025）发现小模型的失败多为语法错误，把约束解码列为未来方向；但消除错误的方法至今没有系统研究（→ 引出研究问题）
  - 解码时约束 · 进展：方法成熟——解码时屏蔽不合法的 token，无需微调即可保证输出合法（EMNLP 2023）；也有工作警告约束会扭曲模型原有的分布、损害推理（完整出处见参考文献页）
  - 解码时约束 · 空白：在 PDDL 上只有一项实测（Kagitha 等，2025）——积木世界不变、物流任务归零，原因没有解释；何时有效、何时失效？（→ 子问题 ①）
  - 生成后验证与修复 · 进展：验证已被广泛使用——以求解器或环境的报错驱动修复，或用反馈训练模型（2024–2026）；但「可求解」不等于「忠实于任务」（Rosa 等，2026）
  - 生成后验证与修复 · 空白：现有验证以「能否求解」为准；不看标准答案的检查能发现多少错误、误报多少、能否用来决定何时推理？（→ 子问题 ②③）
  - 本项目定位：不训练模型，只在推理时介入——把三条路线的方法放进同一套实验，系统比较各自能消除什么、代价多少
- **Fact IDs**: research_brief §4；papers/README.md A1–A5、B1–B6、C2、C8、C9、D1、D3、D4

#### Slide 06 - 研究设计

- **Audience move**: 知道要比较什么 → 知道怎样比较：每个研究问题对应哪种方法、在什么设置下测
- **Relationships**: 三个研究问题 order 且各自 link 一种方法（约束层级 / 两个验证器 / 组合分析）；约束层级 L0–L4 order（约束逐级加强）；设置 membership 全部实验
- **Composition**: 顶部一句目的；左侧三行子问题的简短标题与对应方法（问题原文已在第 4 页，不重复）；右侧约束层级小表；底部设置条
- **Title**: 研究设计：用同一套设置回答三个子问题
- **Core message**: 同一套模型、题目与指标下，分别测量约束、验证与按需推理能消除什么、代价多少
- **Content**:
  - 目的：在同一套题目与模型上，量出每种做法能消除什么错误、代价多少
  - 问题一 · 解码时约束 → 方法：约束层级 L0–L4（右表），逐级收紧；从只管格式到管到对象，与不加约束（L0）逐题配对比较
  - 问题二 · 生成后验证 → 方法：两个验证器，都不看标准答案——状态不变量（描述的世界是否可能）；可解性（目标能否到达）；在 300 道标准答案上零误报
  - 问题三 · 按需推理 → 方法：组合分析——先直接生成并验证，只对报错的题改用「先推理、后作答」（L4）的结果
  - 约束层级表：L0 无约束：任意文本 · L1 通用语法：合法的 PDDL 结构 → 可解析 · L2 领域条件语法：仅 domain 中声明的谓词、类型与参数个数 → 谓词与参数正确 · L3 对象条件语法：先声明对象，再把参数限定为已声明对象 → 参数均为已声明对象 · L4 先推理后约束：先自由推理，再在 L2 下作答（原生思考 / 提示式分析）
  - 设置：3 个 domain（blocksworld、gripper、floor-tile）· 6 个模型（Qwen2.5-0.5B/1.5B/3B/7B、Qwen3-4B、Qwen3.8-27B）· 每设置 100 题 · 主指标：语义等价 · 逐题配对检验，±2 个百分点以内视为噪声（统计细节见附录 A5）· 验证器健全性：300 道标准答案零误报
- **Visualization**: constraint-levels（table/record_table，5 行 × 3 列：层级 / 解码时允许的输出 / 由构造保证的性质）
- **Native-ready**: constraint-levels=yes
- **Fact IDs**: research_brief §5

### Part 2: 初步结果

#### Slide 07 - 发现一：解码时约束

- **Plain-language rule**: 右栏每条先用一句易懂的结论（加粗）说明发现，再用一行小字给支撑数字；图上方一句「读图」说明；置信区间与 p 值保留为小字
- **Audience move**: 期待约束解码提高准确率 → 接受「约束只消除形式错误，而大模型已无形式错误可消除」，并知道唯一的例外及其原因
- **Relationships**: 5 个模型 order（按规模）；每个模型的输出 parent 四类构成；形式错误占比 link 约束是否有效；Qwen3-4B × floor-tile contrast 其余设置
- **Composition**: 左侧约 60% 为堆叠横条图（每模型一条，四段）；右侧解读栏：合并效应、唯一例外、一句结论
- **Title**: 语法约束只能纠正格式错误，而大模型的错误几乎都不在格式上
- **Core message**: 约束解码不改变语义等价率；失败中形式错误的占比，可以预先判断约束是否有效
- **Content**:
  - 栏目小标：发现一 · 解码时约束
  - 图题：无约束（L0）输出的构成，blocksworld + gripper，每模型 100 题
  - L1–L3 按构造保证 100% 合规；各模型逐题对比无约束，改对与改错都不超过 2 题
  - 合并 10 个设置（800 对配对输出）：L2 对语义等价率的效应 +0.4 个百分点，95% 置信区间 [−0.6, +1.3]；L3 为 +0.8 [−0.2, +1.7]
  - 唯一显著的例外：Qwen3-4B × floor-tile，L2 使语义等价 44 → 52（改对 8、改错 0，p = 0.008）；该模型把描述中的 above 直接写成谓词（domain 中应为 up），并遗漏收尾括号——形式错误占其失败的 50%，其余设置为 0–19%
  - 结论：约束能不能帮上忙，取决于模型犯的是不是格式错误（失败中格式错误的占比可预先判断约束是否有效）
- **Visualization**: error-composition（chart/stacked_bar_chart，横向；类别 Qwen2.5-0.5B / 1.5B / 3B / 7B、Qwen3.8-27B；系列 语义等价 [0, 1, 17, 13, 72]、形式错误 [19, 6, 12, 0, 0]、形式合规但语义错误 [55, 73, 71, 87, 28]、达到长度上限 [26, 20, 0, 0, 0]；颜色 语义等价 = 深墨、形式错误 = 深蓝、形式合规但语义错误 = 人大红、截断 = Muted data）
- **Native-ready**: error-composition=yes
- **Fact IDs**: research_brief §6 发现一

#### Slide 08 - 发现二：生成后验证

- **Plain-language rule**: 右栏每条先用一句易懂的结论（加粗）说明发现，再用一行小字给支撑数字；图上方一句「读图」说明；置信区间与 p 值保留为小字
- **Audience move**: 不清楚剩余错误是什么 → 理解剩余错误多是物理上不可能的状态，且不看答案的验证器能以零误报发现大部分；同时知道验证的边界
- **Relationships**: 不可能状态示例 membership 形式合规但语义错误；4 个模型的发现比例 contrast 误报为零；floor-tile 与反馈修复为边界 contrast 主结论
- **Composition**: 左上为一个不可能状态的示例（两行 PDDL + 一句说明）；左下为横条图（发现比例），每条旁标「查出 / 内容错误数」「误判 / 答对题数」两列；右侧为三条发现（错在哪里 / 怎么查 / 查得准，第三条配 74%–96% 主数字），无边界段
- **Title**: 内容错误大多描述了一个不可能的世界，不看答案也能查出来
- **Core message**: 两个不依赖标准答案的验证器发现了 74%–96% 的剩余错误，对正确答案零误报（验证的边界——floor-tile 召回 10%、反馈修复不显著——移出正文，见研究简报与局限页）
- **Content**:
  - 栏目小标：发现二 · 生成后验证
  - 典型错误：一块积木同时位于桌面和另一块积木之上；一块积木没有任何位置；目标要求一块积木上放两块——格式完全合法，物理上不可能
  - 示例代码：(on-table b1) (on b1 b2) → 违反状态不变量：b1 不能同时在桌面上和 b2 上
  - 图题：形式合规但语义错误的输出中被两个验证器发现的比例（blocksworld + gripper，L0）
  - 误报：正确答案被误报 0/17、0/13、0/35、0/72
  - 列名：「查出 / 内容错误数」「误判 / 答对题数」；图下一行例子：Qwen2.5-3B 有 71 道格式正确、内容错误，验证器查出 68 道（96%）；它答对的 17 道，没有一道被判为错误
- **Visualization**: detection-rate（chart/horizontal_bar_chart；类别 Qwen2.5-3B、Qwen2.5-7B、Qwen3-4B、Qwen3.8-27B；值 96、74、80、86（%）；分子/分母标注 68/71、64/87、45/56、24/28；颜色人大红）
- **Native-ready**: detection-rate=yes
- **Fact IDs**: research_brief §6 发现三

#### Slide 09 - 发现三：按需推理

- **Plain-language rule**: 右栏每条先用一句易懂的结论（加粗）说明发现，再用一行小字给支撑数字；图上方一句「读图」说明；置信区间与 p 值保留为小字
- **Audience move**: 以为要提高准确率就得每题都推理 → 看到由验证器决定何时推理可以用约三分之一的计算量达到同等准确率，且从不改错
- **Relationships**: 直接生成 / 每题都推理 / 按需推理 三种做法 contrast（准确率与计算量两个维度）；推理的规模门槛 link 按需推理的价值；按需推理上限 link 验证器召回率
- **Composition**: 左侧两个并排小图：语义等价率柱图与每题 token 柱图，同一颜色编码；右侧解读栏：规模门槛、零改错、上限
- **Title**: 只在验证不通过时才推理：准确率不变，计算量约为三分之一
- **Core message**: 27B 上按需推理达到与每题都推理相同的 96%，token 仅为后者的 31%，且在全部 12 个组合中从未改错
- **Content**:
  - 栏目小标：发现三 · 按需推理
  - 做法：先直接生成并验证，只对验证器报错的实例改用先推理后作答（L4）的结果
  - 图题：Qwen3.8-27B · 原生思考 · blocksworld + gripper
  - 语义等价：直接生成 72% · 每题都推理 96% · 按需推理 96%（改对 24、改错 0，p = 1×10⁻⁷）
  - 每题 token：240 · 3744 · 1160（按需推理为每题都推理的 31%）
  - 推理本身只对 27B 有效：Qwen3-4B 原生思考 35 → 29，Qwen2.5-3B 提示式分析 17 → 8；按需推理后分别为 35 → 41、17 → 17，不再有害
  - 全部 12 个组合中，按需推理从未改错一道原本正确的题
  - 限制：按需推理的上限取决于验证器能发现多少错误——floor-tile 上 27B 按需推理为 82%，低于每题都推理的 96%
  - 注：按需推理结果由已有的 L0 与 L4 输出离线组合得出；解码为贪心，实时运行应得到相同输出（±2 个百分点内）
  - 相关工作：按需推理思路与 LLM 级联（Yue 等，ICLR 2024）、自适应推理（Tu 等，NeurIPS 2025）相通；本项目的不同在于以不看标准答案的符号验证作为触发条件
- **Visualization**: gating-accuracy（chart/column_chart；类别 直接生成、每题都推理、按需推理；值 72、96、96（%）；颜色 Baseline data / Secondary accent / Primary）；gating-cost（chart/column_chart；同类别；值 240、3744、1160（token/题）；同颜色）
- **Native-ready**: gating-accuracy=yes; gating-cost=yes
- **Fact IDs**: research_brief §6 发现二、发现四

### Part 3: 结论、计划与致谢

#### Slide 10 - 结论

- **Audience move**: 听完各项结果 → 带走一句核心结论和三个对应数字
- **Relationships**: 三个子问题 order，与第 4 页一一对应；每个子问题 parent 一个关键数字
- **Closing impact**: 结论句「符号系统更适合在生成之后介入」必须出现；三行结论各配一个关键数字和一行说明其含义的小字
- **Composition**: 常规页眉；宋体结论句居上；三行结论（图标 + 位置名 + 一句结论 + 解释数字的小字 + 右侧关键数字）；无致谢色带；页脚左侧为代码与数据链接
- **Title**: 结论：符号系统更适合在生成之后介入
- **Core message**: 语法约束保证格式；生成后验证查出大部分语义错误——由它决定何时推理
- **Content**:
  - 解码时约束：保证语法正确，但不改变语义等价率；小字：+0.4 个百分点＝加约束后正确率的平均变化（10 个设置合并，95% CI [−0.6, +1.3]）
  - 生成后验证：不看标准答案，发现大部分剩余错误，零误报；小字：74%–96%＝「格式正确、内容错误」的输出中被验证器查出的比例（4 个模型）
  - 按需推理：27B 达到与每题都推理相同的 96%；全部 12 个组合零改错；小字：31%＝按需推理每题所需 token 相对每题都推理的比例（27B，1160 对 3744）


#### Slide 11 - 局限与后续计划：工作按创新点推进

- **Audience move**: 知道已有结果 → 知道结果的适用范围，以及结题前按创新点推进的时间表
- **Relationships**: 四条局限 membership 当前工作；计划各项 order（已完成 → 10 月 → 11–12 月 → 12 月），每项 link 题目的一个创新点
- **Composition**: 左侧约 40% 为局限列表；右侧为纵向时间线，已完成项用实心节点，后续用空心节点
- **Title**: 工作按创新点推进：已完成创新点 1，其余排期到结题
- **Core message**: 结论只在已测的 domain 与模型范围内成立；结题前完成实时按需推理、计划验证和「计划–执行–重规划」闭环
- **Content**:
  - 局限与边界：样本口径——每设置 100 题，±2 个百分点以内视为噪声，不作结论 · 按需推理由已有输出离线组合，尚未实时运行（→ 10 月实时运行） · 验证器召回依赖 domain，floor-tile 上仅 10%（→ 10 月加强领域不变量） · 覆盖面——3 个 domain、2 个模型系列
  - 已完成 · 创新点 1（鲁棒翻译）：语法约束保证语法正确，不带来语义收益（+0.4 个百分点）
  - 10 月 · 创新点 3（可验证的信任底座）：实时运行按需推理；加强领域不变量，提升 floor-tile 的召回；把验证扩展到规划器给出的计划本身
  - 11–12 月 · 创新点 2（混合规划循环）：用已有的计划模拟器、验证器与反馈回路搭建「计划–执行–重规划」闭环；12 月撰写报告、结题

#### Slide 12 - 致谢

- **Audience move**: 听完汇报 → 汇报结束，进入问答
- **Relationships**: none
- **Composition**: 与封面同款的人大红玉兰整版底图，右上白色校名标识，画面中央一行宋体白字；按用户要求不放任何其他内容
- **Title**: 感谢各位老师
- **Core message**: 汇报结束，感谢各位老师
- **Content**:
  - 感谢各位老师
- **Images**: ruc_magnolia_red.jpg 整版；ruc_logo_white.png 右上

### Part 4: 参考文献

#### Slide 13 - 参考文献

- **Audience move**: 追问出处 → 找到页面上引用的完整文献
- **Relationships**: 文献按三条路线分组 membership
- **Composition**: 两栏紧凑文献列表，按「形式化管线 / 解码时约束 / 生成后验证与修复」分组
- **Title**: 参考文献
- **Core message**: 页面上引用的文献均可在此查到完整题名与出处
- **Content**:
  - 形式化管线：Liu et al. LLM+P: Empowering Large Language Models with Optimal Planning Proficiency. arXiv 2023 · Kambhampati et al. LLMs Can't Plan, But Can Help Planning in LLM-Modulo Frameworks. ICML 2024 · Zuo et al. Planetarium: A Rigorous Benchmark for Translating Text to Structured Planning Languages. NAACL 2025 · Huang et al. On the Limit of Language Models as Planning Formalizers. ACL 2025
  - 解码时约束：Geng et al. Grammar-Constrained Decoding for Structured NLP Tasks without Finetuning. EMNLP 2023 · Mündler et al. Type-Constrained Code Generation with Language Models. PLDI 2025 · Zhang et al. Decode-Time Grammars: Constrained LLM Generation over a Refinement Order of Grammar Fragments. arXiv 2026 · Park et al. Grammar-Aligned Decoding. NeurIPS 2024 · Beurer-Kellner et al. Guiding LLMs The Right Way: Fast, Non-Invasive Constrained Generation. ICML 2024 · Banerjee et al. CRANE: Reasoning with Constrained LLM Generation. ICML 2025 · Kagitha et al. Unifying Inference-Time Planning Language Generation. arXiv 2025
  - 生成后验证与修复：Mahdavi et al. Leveraging Environment Interaction for Automated PDDL Translation and Planning with Large Language Models. NeurIPS 2024 · Gong et al. Iterative Formalization and Planning in Partially Observable Environments (PDDLego+). Findings of ACL 2026 · Jiang et al. Toward Secure and Reliable PDDL Formalization of Large Language Models with Planner-in-the-Loop Feedback. arXiv 2026 · Zhang et al. From Solver Feedback to Faithful Plans: Multi-Role Reinforcement Learning for Symbolic Planning. arXiv 2026 · Rosa et al. Grounded Evaluation and Repair for NL-to-PDDL Problem Generation. arXiv 2026
  - 按需推理（第 9 页按需推理的相关工作）：Yue et al. Large Language Model Cascades with Mixture of Thoughts Representations for Cost-efficient Reasoning. ICLR 2024 · Tu et al. Learning When to Think: Shaping Adaptive Reasoning in R1-Style Models via Multi-Stage RL. NeurIPS 2025
- **Fact IDs**: papers/README.md

### Part 5: 附录

#### Slide 14 - 附录：机理

- **Audience move**: 追问「为什么两阶段约束会出问题」→ 理解语法终点位置导致的屏蔽与失控
- **Relationships**: 朴素切分 link 被屏蔽的 token；被屏蔽 link 失控截断；截断率 order（按模型规模）；对齐切分 contrast 朴素切分
- **Composition**: 左侧机理说明（带一小段 PDDL 光标位置示意）；右侧截断率柱图；底部一行语义层面的同类现象
- **Title**: 机理：语法在哪里结束，比它允许什么更要紧
- **Core message**: 第一阶段若在 (:objects …) 的右括号处结束，模型想写的 token 被屏蔽，小模型因此失控
- **Content**:
  - 栏目小标：附录 · 发现一
  - 两阶段约束若在 (:objects …) 的右括号处结束第一阶段（朴素切分），模型想写的「右括号 + 换行」这个 token 越过了语法终点而被屏蔽，唯一合法的续写是再写一个对象名；探针显示该位置被屏蔽的概率质量为 94%–100%
  - 后果：Qwen2.5-3B 在 floor-tile 上把 init 当作对象名写出并陷入循环
  - 把第一阶段延伸到 (:init 即完全正常
  - 语义层面的同类现象：27B 思考模式下，两阶段约束（L3）使语义等价 95 → 69（改对 1、改错 27，p = 2×10⁻⁷）——推理在阶段边界被丢弃
- **Visualization**: runaway-truncation（chart/column_chart；类别 0.5B、1.5B、3B、7B、27B；值 93、77、38、45、0（%）；颜色深蓝）
- **Native-ready**: runaway-truncation=yes
- **Fact IDs**: research_brief §6 机理

#### Slide 15 - 附录：推理的完整结果

- **Audience move**: 追问「推理到底有没有用」→ 看到完整数字：只有 27B 受益，小模型受损，代价高
- **Relationships**: 4 个模型 × 3 种做法 的矩阵；27B contrast 其余模型；token 代价 link 按需推理的动机
- **Composition**: 左侧矩阵表（27B 行突出）；右侧三条说明
- **Title**: 推理的完整结果：收益只在 27B 上成立，且代价高
- **Core message**: 原生思考把 27B 从 72 提到 96，但 token 约为 15 倍；在小模型上推理无益甚至有害
- **Content**:
  - 栏目小标：附录 · 发现三
  - 表：语义等价题数（blocksworld + gripper，每模型 100 题）
  - 27B 原生思考：改对 25、改错 1（p = 8×10⁻⁷）；提示式分析：改对 17、改错 1
  - 门槛：Qwen3-4B 开启原生思考无提升；提示式分析在 Qwen2.5 上有害（3B：p = 0.004）
  - 代价：每题平均生成 token 由 240 增至 641（提示式）或 3744（原生思考，约 15 倍）
  - floor-tile（描述完好的 50 题）：27B 原生思考 40 → 48（p = 0.04）；提示式分析 40 → 31（p = 0.01，有害）
- **Visualization**: reasoning-matrix（table/comparison_matrix；行 Qwen2.5-3B、Qwen2.5-7B、Qwen3-4B、Qwen3.8-27B；列 直接生成、提示式分析、原生思考；值 [17, 8, —]、[13, 7, —]、[35, 40, 29]、[72, 88, 96]）
- **Native-ready**: reasoning-matrix=yes
- **Fact IDs**: research_brief §6 发现二

#### Slide 16 - 附录：按需推理完整表

- **Audience move**: 追问「按需推理在其他设置上如何」→ 看到 8 个设置的完整结果
- **Relationships**: 8 个设置 membership 按需推理实验；每行 直接生成 / 每题都推理 / 按需推理 contrast；floor-tile 行 contrast 其余
- **Composition**: 整页指标表；表下两行说明
- **Title**: 按需推理的完整结果：8 个设置
- **Core message**: 按需推理在每个设置上都不低于直接生成，推理有害的设置中按需推理消除了损害；floor-tile 上受验证器召回率限制
- **Content**:
  - 栏目小标：附录 · 发现三
  - 表列：设置 / 被标记 / 直接生成 / 每题都推理 / 按需推理 / 每题 token（直接 / 都推理 / 按需推理）
  - Qwen2.5-3B · 提示式 | 80 | 17 | 8 | 17 | 240 / 423 / 585
  - Qwen2.5-7B · 提示式 | 64 | 13 | 7 | 17 | 240 / 412 / 516
  - Qwen3-4B · 提示式 | 54 | 35 | 40 | 47 | 257 / 515 / 554
  - Qwen3-4B · 原生思考 | 54 | 35 | 29 | 41 | 257 / 4484 / 3213
  - Qwen3.8-27B · 提示式 | 24 | 72 | 88 | 88 | 240 / 641 / 430
  - Qwen3.8-27B · 原生思考 | 24 | 72 | 96 | 96 | 240 / 3744 / 1160
  - Qwen3-4B · 原生思考 · floor-tile | 10 | 58 | 66 | 74 | 182 / 5963 / 1229
  - Qwen3.8-27B · 原生思考 · floor-tile | 1 | 80 | 96 | 82 | 202 / 4938 / 351
  - 注：「被标记」为验证器报错的题数；floor-tile 两行为描述完好的 50 题，准确率各列按百分比；其余行为 100 题中的题数
- **Visualization**: gating-table（table/metric_table，8 行 × 6 列）
- **Native-ready**: gating-table=yes
- **Fact IDs**: research_brief §6 发现四

#### Slide 17 - 附录：基准缺陷

- **Audience move**: 追问「为什么 floor-tile 只用 50 题」→ 理解 Planetarium 模板的缺陷及处理方式
- **Relationships**: 模板缺陷 link 机器人位置不可推出；缺陷 link 27B 的一半错误；处理方式 link floor-tile 结果口径
- **Composition**: 左侧展示一句出错的原文（等宽字体，标出 robot2 处）；右侧三条事实与处理方式
- **Title**: 基准缺陷：floor-tile 描述中的机器人位置被模板印错
- **Core message**: 一半 floor-tile 题的机器人位置无法从文字推出，因此 floor-tile 结果只在描述完好的 50 题上报告
- **Content**:
  - 栏目小标：附录 · 数据
  - 原文示例："The robot is at tile robot2"（应为格子名，被印成了机器人名）
  - 测试集中全部 3086 道初始状态直白描述的 floor-tile 题（占该 domain 的 50%）都是如此，标准答案中的机器人位置无法从文字推出
  - 27B 在 floor-tile 上 23 个错误中有 12 个仅差机器人位置，全部落在这些题上
  - 处理：floor-tile 结果在描述完好的 50 题上报告
- **Fact IDs**: research_brief §6 附

#### Slide 18 - 附录：统计方法与实验细节

- **Audience move**: 追问方法细节 → 找到抽样、检验、噪声、解码与验证器的设定
- **Relationships**: 各项设定 membership 实验方法
- **Composition**: 整页两列记录表（项目 / 设定）
- **Title**: 统计方法与实验细节
- **Core message**: 所有比较逐题配对并给出区间，±2 个百分点以内不作结论
- **Content**:
  - 栏目小标：附录 · 方法
  - 抽样：Planetarium 测试集分层抽样，每设置 100 题；floor-tile 另报描述完好的 50 题
  - 检验：逐题配对，McNemar 精确检验
  - 合并效应：Newcombe 配对区间（含连续性校正），经覆盖率模拟验证
  - 噪声：同一配置重跑两次差异达 2 个百分点，±2 以内视为噪声
  - 解码：贪心解码；原生思考的生成上限 8192 token
  - 验证器：状态不变量以 Planetarium 自身声明的前提为准；可解性：标准答案的计划在生成问题上模拟执行（floor-tile 用删除松弛精确判定）；300 道标准答案全部通过（零误报）
  - 代码与数据：github.com/wayward0/DoCoDe（95 项自动测试），作为表格下方的独立链接行
- **Visualization**: method-record（table/record_table，6 行 × 2 列）
- **Native-ready**: method-record=yes
- **Hyperlinks**: 「github.com/wayward0/DoCoDe」→ https://github.com/wayward0/DoCoDe
- **Fact IDs**: research_brief §5、§9；PLAN.md §11

## X. Speaker Notes Requirements

- **Generation**: enabled
- **Filename**: match each SVG filename under `notes/`
- **Content**: 逐页讲稿，每页开头标注建议时长（秒）；只使用页面与 research_brief.md 中的事实；正文页讲稿合计约 5 分 55 秒；参考文献与附录页讲稿为问答时的简短口述要点
- **Total duration**: 正文约 5 分 55 秒（P01 15s、P02 35s、P03 25s、P04 55s、P05 25s、P06 25s、P07 40s、P08 35s、P09 50s、P10 15s、P11 30s、P12 5s），限时 6 分钟
- **Notes style**: 书面规范的口述体：完整句子，术语首次出现时释义，不用口语化表达，也不用论文腔
- **Presentation purpose**: 6 分钟内讲清研究问题与定位、相关工作空白、初步结论与结题计划，通过开题评审

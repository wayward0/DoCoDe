<!-- ppt-master-schema: spec-lock/v1 -->
# Execution Lock

## canvas
- viewBox: 0 0 1280 720
- format: PPT 16:9

## communication
- primary_language: zh-CN
- audience: NLP 课程任课老师与同学，熟悉 NLP/LLM，多数未接触自动规划与 PDDL
- objective: 6 分钟内讲清研究问题与定位、相关工作空白、初步结论与结题计划，使听众记住语法约束只保格式、生成后验证能发现大部分剩余错误并决定何时推理，从而通过开题评审
- core_message: 语法引导解码保证语法正确但不保证语义完备；符号系统更合适的介入位置是生成后验证，并由验证器决定模型何时推理
- consumption_mode: balanced

## mode
- mode: custom
- mode_references: instructional, pyramid
- mode_behavior: 按研究汇报的建构顺序推进：背景与问题、相关工作、研究设计、三个发现、结论、局限与计划、致谢；三个发现依次对应第 4 页提出的三个子问题（解码时约束、生成后验证、按需推理）。每页标题是可被图表核对的结论句，结论先于细节；结果页先给结论，再用图表与数字支撑，最后给出边界或例外；观察、推断与计划在措辞上严格区分，阴性结果如实呈现。

## visual_style
- visual_style: custom
- visual_style_references: swiss-minimal, editorial
- visual_style_behavior: 以 swiss-minimal 的精确网格和留白为骨架：左右 64 px 边距，12 列网格，结论句固定在标题下方；装饰近乎为零，只用发丝线、细分隔线和极少量色块。以 editorial 的期刊层级为补充：页眉一条人大红细线加小号校名标识，栏目小标用小号字与字距，正文与注释之间用细线和字号区分，出处以脚注写在页面底部。卡片只在确需分组时使用，直角或 4 px 小圆角、无阴影；图表为扁平原生图表，无渐变和立体效果。玉兰线描只出现在封面与致谢页。

## colors
- background: #FFFFFF
- secondary_bg: #F6F3EE
- primary: #9A0001
- accent: #063771
- secondary_accent: #CEAB6E
- body_text: #1F2329
- secondary_text: #5F6670
- divider: #D9D4CC
- baseline_data: #8E949C
- muted_data: #D5D8DC
- gold_text: #86662A

## typography
- font_family: "PingFang SC", "Helvetica Neue", sans-serif
- title_family: "PingFang SC", "Helvetica Neue", sans-serif
- body_family: "PingFang SC", "Helvetica Neue", sans-serif
- display_family: "Songti SC", "Times New Roman", serif
- code_family: Menlo, monospace
- body: 24
- title: 36
- cover_title: 56
- subtitle: 28
- lead: 26
- hero_number: 72
- annotation: 18
- code: 18
- kicker: 16
- footnote: 14

## icons
- library: tabler-outline
- stroke_width: 2
- inventory: tabler-outline/filter, tabler-outline/list-check, tabler-outline/arrows-split-2

## images
- cover_bg: images/ruc_magnolia_red.jpg | source=user | crop=adaptive
- logo_white: images/ruc_logo_white.png | source=user | crop=no-crop
- logo_red: images/ruc_logo_red.png | source=user | crop=no-crop

## page_rhythm
- P01: anchor
- P02: dense
- P03: dense
- P04: breathing
- P05: dense
- P06: dense
- P07: dense
- P08: dense
- P09: dense
- P10: breathing
- P11: dense
- P12: anchor
- P13: dense
- P14: dense
- P15: dense
- P16: dense
- P17: dense
- P18: dense

## page_visualizations
- P06: table/record_table
- P07: chart/stacked_bar_chart
- P08: chart/horizontal_bar_chart
- P09: chart/column_chart
- P14: chart/column_chart
- P15: table/comparison_matrix
- P16: table/metric_table
- P18: table/record_table

## pptx_structure
- mode: flat
- template_reuse_scope: style

## forbidden
- `mask`, `<style>`, `class`, external CSS, `<foreignObject>`, `textPath`, `@font-face`, `<animate*>`, `<set>`, `<script>` / event attributes, `<iframe>`
- HTML named entities in text; write typography as raw Unicode and escape XML reserved characters
- 我并不是统计学院的学生，我希望只保留中国人民大学这一特征就可以 (user)

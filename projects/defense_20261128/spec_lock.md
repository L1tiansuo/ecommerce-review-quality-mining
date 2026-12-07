<!-- ppt-master-schema: spec-lock/v1 -->
# Execution Lock

## canvas
- viewBox: 0 0 1280 720
- format: ppt169

## communication
- primary_language: zh-CN
- audience: 软件工程课程设计答辩评委，熟悉工程规范、不熟悉文本挖掘，已读过说明书与源码
- objective: 用可核查的数字证明评论可被度量为质量、指标可信且系统可复现，同时主动交代三项未达标及其原因，使评委认可这是一次完整闭环
- core_message: 把非结构化评论变成可比较、可追溯的质量度量；12.6 万条真实评论与 300 条人工金标是全部结论的依据
- consumption_mode: balanced

## mode
- mode: pyramid

## visual_style
- visual_style: custom
- visual_style_references: swiss-minimal, data-journalism
- visual_style_behavior: 纯白底、直角、无阴影无渐变；以发丝线（1px #E3E8E6）与留白分隔信息块，标题下压一条 48px 青绿短线作为全篇唯一装饰；数据面板不套卡片底色，用细网格与单一主色序列呈现；每页收敛为一个论断加一组证据，装饰密度低、留白节奏稳定。

## colors
- background: #FFFFFF
- secondary_bg: #F5F7F6
- primary: #0C8778
- accent: #D9822B
- secondary_accent: #2F5597
- body_text: #1F2328
- secondary_text: #5A6672
- divider: #E3E8E6

## typography
- font_family: Times New Roman, SimSun, 宋体, serif
- title_family: SimHei, Arial, sans-serif
- body_family: Times New Roman, SimSun, 宋体, serif
- data_family: Cambria, Times New Roman, serif
- body: 22
- title: 40
- subtitle: 28
- annotation: 16
- counter: 56
- data: 64

## icons
- library: none
- inventory: none

## images
- p26: images/mining-crop.png | source=user | crop=adaptive
- p27: images/profile-crop.png | source=user | crop=adaptive
- p28: images/alerts-crop.png | source=user | crop=adaptive
- p29: images/dashboard-live-crop.png | source=user | crop=adaptive

## page_rhythm
- P01: anchor
- P02: breathing
- P03: dense
- P04: dense
- P05: anchor
- P06: dense
- P07: dense
- P08: dense
- P09: breathing
- P10: dense
- P11: dense
- P12: dense
- P13: dense
- P14: breathing
- P15: dense
- P16: breathing
- P17: dense
- P18: dense
- P19: anchor
- P20: dense
- P21: dense
- P22: dense
- P23: dense
- P24: breathing
- P25: dense
- P26: dense
- P27: dense
- P28: dense
- P29: dense
- P30: dense
- P31: breathing
- P32: dense
- P33: dense
- P34: dense
- P35: dense
- P36: breathing
- P37: anchor

## pptx_structure
- mode: flat

## forbidden
- `mask`, `<style>`, `class`, external CSS, `<foreignObject>`, `textPath`, `@font-face`, `<animate*>`, `<set>`, `<script>` / event attributes, `<iframe>`
- HTML named entities in text; write typography as raw Unicode and escape XML reserved characters

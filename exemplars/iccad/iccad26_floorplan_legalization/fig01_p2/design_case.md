# 同尺度宏单元布局对照 / Matched-scale floorplan comparison

**出处**　*Quality-Preserving Legalization for Analytical Floorplanning*，ICCAD 2026，Figure 1。四幅图追踪 ariane133 RISC-V 核中相同的五个数据缓存宏单元。

**Figure caption**（修复上下文文件中损坏的求和符号）

> Figure 1: Analyzing the positions and topology of 5 data cache macros in ariane133 RISC-V core. (a) Placement produced by analytical placer RePlAce. The convex hull is shown in gray. (b) Greedy method flips 3 pairs of topological orders (∑‖·‖₂=494). (c) LP method preserves all orders but incurs a large displacement (∑‖·‖₂=789). (d) Our method preserves all orders with low displacement (∑‖·‖₂=431). Red arrows represent the displacements before and after legalization.

**复现指标**　2146 × 395 px，ink_iou = 0.9668，mae = 1.14。

## 适用原文场景 / When to Use

当论文需要同时回答“对象移动了多远”和“对象之间的相对次序是否改变”时，可在相同坐标范围内并列展示初始布局和各方法的结果。本例中，Greedy 的总位移小于 LP，却翻转了三对宏单元的次序。沿着相同字母逐图对照，可以核查单看位移总数容易忽略的变化。

## 原文语义 → 视觉元素映射 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 中的实现 |
|---|---|---|
| 五个特定的 data cache macros | 各面板沿用 A–E 字母、对应底色和深色描边，矩形中心表示物理位置 | `PLACEMENTS`、`PALETTE`、`macro_box` |
| 其余宏单元构成布局背景 | 低对比度矩形随方法改变位置，显示局部密度 | `BACKGROUND`、`plot-clip` |
| 初始布局及合法化后的空间关系 | 四图共用微米刻度。灰、红、橙、绿的凸包连接外围宏中心，使整体形状可比 | `LAYOUT`、`project`、`METHODS` 中按周向排列的顶点 |
| 每个宏相对初始位置的移动 | 红色曲箭头从初始位置附近指向新位置，端点避让标签 | `ARROW_CURVES`、`draw_arrow` |
| 三种方法的总位移 | 面板标题列出欧氏位移之和 494、789、431，与各自几何结果相邻 | `METHODS`、`draw_caption` |

## 可迁移改造点 / Adaptation Guide

1. 按同一对象顺序替换各方法的 `PLACEMENTS`，以 µm 输入中心坐标。用 `BACKGROUND` 填入其余宏中心，在 `LAYOUT` 中设置宏尺寸、绘图区范围与共同缩放比例。
2. 更新 `METHODS` 的标题、位移总和与凸包顶点。顶点须沿边界顺序列出，内部对象仍显示标签。改变标题长度时，同步调整 `draw_caption` 中的前缀宽度。
3. 为每个新结果更新 `ARROW_CURVES` 的起点、两个控制点和终点。让箭头指向对应宏，并在密集区域留出字母和箭头尖端的空间。

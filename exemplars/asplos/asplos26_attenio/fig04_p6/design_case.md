# 分块矩阵乘法的红石子调度图 · Red-pebble scheduling on a tiled CDAG

**来源 / Source**　*I/O Analysis is All You Need: An I/O Analysis for Long-Sequence Attention*, ASPLOS 2026, Figure 4, p. 6.

**原图注 / Caption**

> Figure 4. CDAG of a tall-and-skinny MMM with optimized scheduling to minimize I/O operations. Red pebbles indicate data elements resident in on-chip fast memory. The red frame in matrix 𝐶 delineates the current subcomputation 𝑉ᵣ.

**复刻指标 / Fidelity**　937 × 524 px，ink_iou = 0.9512，mae = 1.96。

## 适用原文场景 / When to Use

当论文给出 I/O 下界，并用具体调度说明如何达到该界时，可用这类图将容量约束落到一次计算上。读者可以从 A、B 的输入块沿依赖箭头找到 C 中正在执行的子计算，再结合前一块的位置理解数据复用。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python / SVG 定位 |
|---|---|---|
| 两个细长输入矩阵沿不同维度分块 | A 用绿色斜面，B 用蓝色横面，N、d 标注矩阵维度 | `SOLIDS` 中的 `matrix-a`、`matrix-b` |
| 输入块大小分别为 a × d 与 b × d | 输入面上的两个红框标为 αᵣ、βᵣ，括线标出 a、b | `a-tile`、`b-tile`、`dimension-brackets` |
| 执行 Vᵣ 时最多同时驻留 ad + bd + ab 个顶点 | 用红色实心圆统一标示驻留状态。各组圆点是顶点示例，容量由分块尺寸计算 | `pebble_rows()`、`PALETTE["resident"]` |
| 当前子计算使用输入元素和前一层的部分结果 | 三支黑箭头汇入同一输出顶点。C 内的红框定位 Vᵣ，下方黑框定位 Vᵣ₋₁ | `dependency()`、`active-output`、`previous-output` |
| 调度按不同方向推进以复用数据 | 黑底编号和蓝色箭头给出推进次序，黑色细箭头给出数据依赖 | `draw_schedule()` |

## 可迁移改造点 / Adaptation Guide

1. **重排矩阵与分块。** 在 `SOLIDS` 中调整各块的后上角、水平跨度、斜向投影长度和高度。用 `draw_annotations()` 将括线、引线和变量名对准新边界。
2. **表达新的驻留集合。** 修改 `main()` 中传给 `pebble_rows()` 的行起点、层内偏移和填色，并移动 `dependency()` 的端点，使其落在对应顶点边缘。
3. **更换调度或版式。** 在 `draw_schedule()` 中同步调整箭头方向与编号位置。`LAYOUT` 控制画布、线宽、节点半径及默认字号，`PALETTE` 和 `FONTS` 控制颜色和字体。

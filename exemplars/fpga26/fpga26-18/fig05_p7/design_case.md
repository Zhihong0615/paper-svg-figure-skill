# 缓冲区布局对照图 · Buffer partitioning comparison

**论文来源 / Source**　*SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry*，FPGA ’26，图 5。

**图注 / Caption**　“Figure 5: Traditional vs diagonal partitioning buffer element layout.”

**复现指标 / Fidelity**　1011 × 587 px，ink_iou = 0.9938，mae = 2.16（RGB 通道，0–255）。

## 适用原文场景 / When to use

当论文用存储布局解释并行访问能力时，可并排画出同一组逻辑元素，让读者沿着一种颜色追踪它们的物理位置。本文假设每个缓冲区每周期可读一个元素。以紫色的 `(i,0)` 为例，左图的四个元素共用一个缓冲区，读完需要四个周期；右图把它们分散到四个缓冲区，可以在一个周期内同时读出。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 论文概念 | 图中如何读取 | draw.py 实现 |
|---|---|---|
| P 个缓冲区，每个深度为 D | 水平箭头标出 P，竖直箭头标出 D。每个黑框表示一个缓冲区，底部括号将这些缓冲区归为一组。 | `LAYOUT["buffers"]`、`LAYOUT["depth"]`、`annotations()` |
| 元素身份与物理位置 | 标签 `(d,j)` 表示深度索引与逻辑分区索引。颜色始终跟随 j，黑框的位置表示物理缓冲区编号 b。 | `label()`、`SERIES`、`PALETTE` |
| 传统分区 | 固定 j 的元素在同一黑框中纵向排列，每个缓冲区内只有一种颜色。 | `draw_panel()` 中 `j = b` |
| 对角分区 | 每向下一行，同色元素向右移一个缓冲区，到最右端后回绕。在此 4 × 4 示例中，任一逻辑行或列的四个元素都落在不同缓冲区。 | `j = (b - d) % buffers`，等价于 `b = (j + d) % buffers` |

## 可迁移改造点 / Adaptation guide

- **改变规模**　在 `LAYOUT` 中设置缓冲区数量、深度、单元边长与列间距，同时调整外框底边、画布和面板起点，并在 `annotations()` 中对齐箭头与括号。深度超过缓冲区数量时，同一逻辑列会再次使用同一缓冲区，需重新核对周期数。
- **替换布局策略**　在 `draw_panel()` 中修改物理位置 `(b,d)` 到逻辑索引 j 的映射，在 `PANELS` 中更新标题。保留同一元素的颜色和标签，便于在两幅图中追踪。
- **调整类别和排版**　在 `SERIES` 与 `PALETTE` 中同步增减填充色及描边色，在 `FONTS` 与 `LAYOUT` 中调整字体、字号和基线。

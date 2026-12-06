# 同一精度下的实现对比 / Grouped peak-throughput chart

**来源 / Source**　《Jack of All Scales: A Versatile FPGA Tensor Block for MXFP Precisions》，FPL 2026，Fig. 3。

**原图注 / Caption**　“Fig. 3: Performance results for different MXFP formats and implementation styles when filling the Agilex-5 device with dot product units, assuming no frequency degradation as the device is filled up.”

**复刻检验 / Fidelity**　809 × 350 px，ink_iou = 0.9574，mae = 1.91。柱高根据原图刻度反推，数值为近似值。

## 适用原文场景 / When to Use

当段落同时讨论数值格式和硬件实现如何影响吞吐量时，把每种格式下的实现并排放置。读者既可以比较同组柱高，也可以沿同一颜色观察实现随格式的变化。例如，Packed DSPs 在 E3M2 组高于 Optimized SL，在 E2M3 组略低于它。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 对应位置 |
|---|---|---|
| 五种 MXFP 格式 | 横轴五个等距柱组，每组共用一个格式标签 | `DATA` 的键及其顺序 |
| 实现方式和运算模式 | 五种固定颜色和组内位置，左上角图例给出名称 | `SERIES`、`PALETTE`、`draw_legend()` |
| Agilex-5 的峰值吞吐量 | 从共同零基线量起的柱高，纵轴单位为 TFLOPS，虚线每隔 2 TFLOPS | `DATA` 的值、`LAYOUT["unit_height"]`、`draw_plot()` |
| 前三组仅绘出四种实现 | 保留第五个柱位的空白，使其余实现位置一致 | `DATA` 中 Tensor Mode 的 `None` |
| 点积单元填充至 ALM 或 DSP 首先耗尽，且假设频率恒定 | 每根柱代表该条件下的性能上界。图注说明频率假设，正文指出软逻辑用量较大的实现更易受降频影响 | `DATA` 的数值含义，由配套图注说明 |

## 可迁移改造点 / Adaptation Guide

1. 用新论文的数据替换 `DATA`。每行按 `SERIES` 的顺序填值，缺项使用 `None`，实测零值填写 `0`。
2. 在 `SERIES` 和 `PALETTE` 中同步修改实现名称、顺序与颜色。系列数量变化时，检查 `bar_fraction`、图例列位置和换列行数。
3. 根据新指标的范围调整 `unit_height`、`draw_plot()` 的刻度范围和轴标题。在新图注中写明数值的计算条件或测量条件。
4. 单栏或双栏排版通过 `LAYOUT` 调整画布、绘图区和图例位置，通过 `FONTS` 调整字体。运行 `python3 draw.py` 重新生成 SVG。

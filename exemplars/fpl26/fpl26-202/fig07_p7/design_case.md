# 多负载边际开销折线图 / Per-crossing latency penalty

**论文来源**　*Design Rules for Extreme-Edge Scientific Computing on AI Engines*，FPL 2026，Fig. 7。

**Original caption**

> Fig. 7. Latency overhead of crossing the AIE-PL boundary. Each experiment has the same dense model with 16 equal layers, always 8 layers in AIE and 8 layers in the PL, varying only the number of crossings. The gradient of the line fit to total latency suggests a latency overhead of 3.9% per crossing.

**复现指标**　1045 × 587 px，ink_iou = 0.8816，mae = 2.49。各点延迟由原图标记中心换算，注释中的开销数值沿用原图。

## 适用原文场景 / When to Use

当论文要估计“每多跨越一次边界，需要多长时间”，可在资源分配固定时扫描跨越次数，用拟合斜率表示单次开销。多组负载共用坐标轴，读者可以同时比较绝对开销和相对开销。本文以仅包含输入、输出的两次跨越为基线。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 实验条件或论点 | 图中编码 | 对应代码 |
|---|---|---|
| 16 个等宽层，AIE 与 PL 各承担 8 层 | 标题第二行列出总层数、batch、精度和平台，图注说明固定分配 | `TITLE` |
| 从 2 次到 14 次跨越，读取总延迟 | 横轴每格 2 次跨越，纵轴以 μs 计，实线连接各测量点 | `CROSSINGS`、`px()`、`py()` |
| 三种层宽对应不同负载 | 64×64 用绿三角，48×48 用橙方块，32×32 用蓝圆点。图例复用同一标记 | `SERIES`、`marker()` |
| 正文报告线性趋势 R² = 0.98 | 各组同色虚线给出线性拟合，可对照测量点的偏离程度 | `plot_series()` |
| 单次绝对开销随层宽而变，相对于各自基线均约为 3.9% | 右下角按图例顺序列出 177、139、101 ns/crossing，并排给出百分比 | `SERIES`、`OVERHEAD_PERCENT`、`annotations()` |

## 可迁移改造点 / Adaptation Guide

1. 将自变量取值写入 `CROSSINGS`，按相同顺序在 `SERIES` 填入每种负载的测量值。`plot_series()` 会重新计算虚线拟合。
2. 根据新实验的单位更新绝对开销注释，以每组基线计算百分比。若各组百分比不同，可将 `OVERHEAD_PERCENT` 移入各自的系列记录。
3. 在 `TITLE` 写入新实验的固定条件，在 `axes()` 更新轴名、单位和刻度。调整 `LAYOUT` 的比例、绘图区与注释框位置，使框内文字避开测量点。`PALETTE` 和 `FONTS` 控制配色与字体。

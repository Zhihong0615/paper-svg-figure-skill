# 参数扫描与面积–延迟权衡 / Parameter sweep and area–latency trade-off

**论文来源 / Source**　*EagerlyElastic: Correct-by-Construction Eager Execution in Dynamically-Scheduled HLS*，FPGA 2026，Figure 7。

**原图图注 / Caption**

> Figure 7: Execution time vs. eager loop re-entry count (𝑛), and execution time in cycles vs. resource usage for different eager loop re-entry count (𝑛). Increased eager execution decreases latency, but increases resource usage. After the condition bottleneck has been eliminated, increasing eager execution does not improve performance, and can reduce performance on nested loops (dashed lines).

**复现指标 / Fidelity**　899 × 742 px，ink_iou = 0.8864，mae = 2.12（RGB 通道取值 0–255）。曲线节点和散点坐标根据原图可见位置估读。

## 适用原文场景 / When to Use

当实验段落同时回答“参数增大到哪里就不再加速”和“这次加速用了多少额外资源”时，可将参数扫描和资源散点图上下排列。本文中，条件计算仍是瓶颈时，增加循环提前重入次数可缩短执行时间。瓶颈消除后，部分内核的周期数趋于稳定，嵌套循环还可能变慢。两图共用周期纵轴与内核配色，便于读者把上图的收益与下图的 LUT 成本联系起来。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 参数 𝑛 决定提前重入次数 | 上图横轴为 𝑛，纵轴为归一化执行周期；曲线的下降与平台分别表示加速与收益饱和 | `SERIES` 的折线节点，`axes(..., "sweep")` |
| 嵌套循环可能因继续增加 𝑛 而变慢 | 虚线标出这组内核，谷底后的上升表示执行周期增加 | `SERIES` 的布尔值控制虚线，`DASH_PHASE` 调整起点 |
| 不同内核对同一优化的响应不同 | 每个内核跨面板复用一种颜色，右侧图例提供编号与名称 | `PALETTE`、`SERIES`、`legend` 分组 |
| 吞吐收益伴随 LUT 成本 | 下图每个可见圆点表示一种配置；左下方同时对应较少 LUT 和较少周期，可据点集判断帕累托前沿 | `MARKS` 中的归一化二元组，`kernel-markers` 分组 |
| 与原设计比较 | 黑色叉号定位约 (1, 1) 的基线，红色箭头说明两个指标的优化方向 | `baseline()`、`optimization-directions` 分组 |

## 可迁移改造点 / Adaptation Guide

1. 替换 `SERIES` 的内核名、颜色键、线型和参数扫描节点。替换 `MARKS` 中各配置的（归一化资源，归一化周期），并对两个指标使用同一基线设计。
2. 通过 `LAYOUT` 调整画布、面板边界、数据范围与点半径。在 `axes()` 中同步修改刻度位置、数值格式和单位。若新实验以吞吐率为纵轴，需同步调整优化方向箭头。
3. 更改内核数量后，调整 `LEGEND_ROWS` 和 `LEGEND_BASELINES`。通过 `FONTS` 和 `PALETTE` 选择字体与色系，运行 `python3 draw.py` 生成 SVG。

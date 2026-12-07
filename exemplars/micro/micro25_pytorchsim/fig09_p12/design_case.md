# 共用基准的分组柱状图 · Grouped bars with a shared baseline

**来源 / Source**　《PyTorchSim: A Comprehensive, Fast, and Accurate NPU Simulation Framework》，MICRO 2025，图 9，第 12 页。

**原图注 / Caption**　“Figure 9: Normalized runtime for GEMM operations on a chiplet-based NPU under different weight tensor mapping choices.”

**复刻指标 / Fidelity**　1001 × 292 px，`ink_iou = 0.9356`，`mae = 4.16`。

## 适用原文场景 / When to Use

当段落同时讨论“同一工作负载对映射策略有多敏感”与“这种差距如何随负载规模变化”时，可将每个规模排成一组。本文在 GEMM1024 上给出了最清楚的对照。单片 NPU 的归一化运行时间为 1.0，芯粒 NPU 的最佳、随机和最差映射分别为 6.0、12.7 和 20.3。作者用远程访问受限于片外链路带宽来解释这一差距。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念 | 视觉编码 | Python 实现 |
| --- | --- | --- |
| GEMM 从 256 到 2048 的四种规模 | 横轴自左向右排列四组，各组间留白 | `DATA` 的键及顺序 |
| 每个规模以对应的单片 NPU 为基准 | 每组第一根灰柱为 1.0，便于组内比较 | `monolithic` 系列与各行首值 |
| 最佳、随机、最差权重张量映射 | 依次用深蓝、橙、黄三根相邻柱表示，颜色与顶部图例一致 | `SERIES`、`PALETTE`、`draw_legend()` |
| 相对运行时间越高，减速越严重 | 共用线性纵轴，柱顶保留一位小数，直接读出 6.0 和 20.3 等倍率 | `LAYOUT["unit"]` 与 `draw_plot()` |

## 可迁移改造点 / Adaptation Guide

- 替换 `DATA` 的负载名和倍率。每行按 `SERIES` 的顺序填值。复用灰色基准柱时，以本组基准运行时间归一化。
- 在 `SERIES` 中修改系列名、颜色键与图例色块的横坐标。标签变长时同步调整 `LAYOUT["legend_box"]`。
- 组数改变时，组中心会自动均分横轴。调节 `bar_width` 留出组间距。最大倍率改变时，联动调整 `unit` 和 `draw_plot()` 的刻度范围，使最高柱的数值标签与图例之间留有间距。

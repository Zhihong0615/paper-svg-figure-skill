# 双分量分箱分辨率对照图 / Paired binned-resolution plots

**论文来源 / Source**　*DGNNFlow: A Streaming Dataflow Architecture for Real-Time Edge-based Dynamic GNN Inference in HL-LHC Trigger Systems*，FPL 2026，图 1，第 2 页。

**原图图注 / Caption**　“Fig. 1. MET resolutions with Dynamic GNN vs. traditional PUPPI algorithm (bin center = bin of MET values where corresponding resolution is computed, lower resolution = higher similarity between true and reconstructed values, perp and par = MET vector’s perpendicular and parallel components)”

**复刻指标 / Fidelity**　914 × 457 px，ink_iou = 0.8838，mae = 1.39（0–255 色阶）。

## 适用原文场景 / When to Use

当论文按同一物理量分箱、比较两种重建方法，并提出分量相关的性能主张时，可用并排折线图。本文主张 L1DeepMETv2 改善了 MET 垂直分量的分辨率。读者可在左图逐箱查看洋红线低于红线的区间，再在右图检查平行分量中两线交叉的位置。两图纵轴刻度不同，跨图比较时应读取刻度值。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| L1DeepMETv2 与传统 PUPPI | 每个面板中，洋红线表示 Graph MET，红线表示 PUPPI MET，图例顺序固定 | `PANELS` 的 `graph`、`puppi`，以及 `PALETTE` |
| MET bin center | 两图使用相同横轴，每条折线连接 20 个等距分箱中心处的分辨率 | `LAYOUT["x_origin"]`、`LAYOUT["bin_pitch"]` |
| 垂直与平行分量 | 左图为 u_perp，右图为 u_par，纵轴主刻度分别相隔 10 和 25 | `PANELS["perp"]`、`PANELS["par"]` 的 `major` 和 `spacing` |
| 分辨率越低，重建值越接近真值 | 在同一分箱、同一面板内，位置较低的线对应较好的重建结果 | `draw_panel()` 中的两条 `polyline` |

## 可迁移改造点 / Adaptation Guide

- **替换数据**。本复刻的 `graph` 和 `puppi` 数组保存从原图量取的顶点纵坐标。若有新论文的数值分辨率 `r`，按 `y = zero_y - r * spacing / major` 换算，直接使用原始数值可避免读图误差。
- **调整坐标**。在 `LAYOUT` 中设置画布和分箱间距，按新范围调整 `PANELS` 中的纵轴尺度。分箱数变化时同步更新 `draw_panel()` 的横轴刻度循环。按主刻度重设 `GRID_RULES` 中的网格位置。
- **调整标识**。在 `draw_panel()` 中替换分量名、轴名和方法名，通过 `PALETTE` 与 `FONTS` 统一改色和字体。两个面板应保持相同的方法配色。

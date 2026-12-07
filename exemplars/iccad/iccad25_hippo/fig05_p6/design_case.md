# 均值参照下的双面板功耗时序图 · Paired power traces with mean references

**来源 / Source**　《HIPPO: A Hierarchy-Preserving and Noise-Tolerant Pre-HLS Power Modeling Framework for FPGA》，ICCAD 2025，第 6 页，图 5。

**原图注 / Caption**　“Fig. 5: Fluctuation of dynamic power measurement (meas.) over time: (a) design with an average (avg.) power of 10 mW; (b) design with an average power of 113 mW.”

**复现指标**　1081 × 416 px，ink_iou = 0.9485，mae = 1.17。曲线坐标从原图量取，数值为近似值。

## 适用原文场景 / When to Use

当段落既要比较不同设计的典型功耗，又要说明单次测量可能偏离均值时，可将两个设计在同一时段的连续读数并排呈现。本文的两个均值相差约一个数量级，但峰谷跨度都约为 10 mW。读者可通过每个面板的纵轴刻度比较绝对波动，再结合均值判断同样的波动对低功耗设计意味着什么。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 两个代表性 FPGA 设计点 | 左右面板分别标记 (a)、(b)，纵轴各自覆盖对应的功耗区间 | 两个 `Panel` 的 `ticks`、`reference_y` 和 `pixels_per_mw` |
| 动态功耗随运行时间变化 | 横轴为秒，纵轴为 mW。浅蓝圆点定位测量值，橙线连接相邻时刻 | `levels`、`sample_period` 与 `draw_panel()` 中的 `points` |
| 平均功耗约 10、113 mW | 绿色虚线贯穿各自的采样区间，图例以 avg. 标识 | `Panel.mean`、`DASH` 和 `legend()` |
| 两组峰谷跨度都约为 10 mW | 读出峰值与谷值，在各自的功耗轴上取差 | `levels` 的极值与纵轴映射 `y(mw)` |

## 可迁移改造点 / Adaptation Guide

- 更换实验时，在 `PANELS` 中替换 `levels`、`mean` 和刻度。复现中每个水平值对应两个相邻采样点。若有逐点原始记录，可在 `draw_panel()` 中直接将各时间戳与功耗配对。
- 更改采样时长时，同步调整 `LAYOUT["sample_period"]`、横轴刻度范围与 `pixels_per_second`。更换物理量时，在 `draw_panel()` 中更新轴名和单位。
- `PALETTE` 控制测量点、折线与均值线的颜色，`FONTS` 控制字族和字号，`LAYOUT` 控制画布、标签基线、线宽及点半径。

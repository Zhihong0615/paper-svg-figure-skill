# 配对堆叠柱状图 · Paired stacked latency bars

**来源 / Source**　*ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression*, FPL 2026, Fig. 8, p. 6.

**原图图注 / Caption**

> Fig. 8: Latency breakdown for SpikingFormer-2-512 under Baseline and APEC-2. For each block, the total execution latency is decomposed into waiting-for-weight-ready (Weight) cycles, buffer cycles, and calculation cycles.

**复刻指标 / Fidelity**　1145 × 677 px，ink_iou = 0.9891，mae = 0.82（RGB 通道取值范围 0–255）。柱段数值根据原图边界估算。

## 适用原文场景 / When to Use

当段落需要解释“局部计算量减少，为何总延迟几乎不变”时，可以将同一模块在优化前后的周期数并列分解。读者先比较两根柱子的总高度，再查看各段的增减。本文中，Enc0.SSA 与 Enc0.FFN 的蓝色计算段缩短，灰色权重等待段增高，两根柱顶几乎齐平；Enc1 两组的柱顶则明显下降。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| 两个编码器中的 SSA 和 FFN | 横轴四组，组名居中，浅灰竖线分组 | `BLOCKS`、`LAYOUT["group_step"]` |
| Baseline 与 APEC-2 | 每组左柱 B、右柱 G2，共用零基线 | `METHODS`、`draw_chart()` |
| 等待权重就绪的开销 | 灰色底段，直接从零比较等待周期 | `Weight` |
| 缓冲及计算开销 | 橙色中段与蓝色顶段，采用相反方向的斜纹 | `PALETTE`、`HATCHES`、`segment()` |
| 每个模块的总执行延迟 | 三段相加得到柱高，纵轴单位为十万周期 | `COMPONENTS`、`LAYOUT["unit"]` |

## 可迁移改造点 / Adaptation Guide

- 在 `BLOCKS` 中替换模块名与两套测量数据。每个三元组按 Weight、Buffer、Calculation 排列，输入实际周期数除以 100,000 后的值。
- 若更换比较方法或开销类别，同步更新 `METHODS`、`COMPONENTS`、`PALETTE`、`HATCHES` 及图例位置。保留统一堆叠顺序，便于跨模块比较同一类开销。
- 根据组数与最大总周期数，调整 `LAYOUT` 中的画布宽度、组距和纵轴比例，以及 `draw_chart()` 的刻度范围和倍率文字。独立制图时可省略 `page_edges()`，该函数仅复现原稿裁切边缘的邻栏字符。

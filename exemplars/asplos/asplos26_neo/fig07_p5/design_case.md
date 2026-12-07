# 跨场景的分位数并列柱图 · Grouped percentile bars

**Paper** — *Neo: Real-Time On-Device 3D Gaussian Splatting with Reuse-and-Update Sorting Acceleration*, ASPLOS 2026, p. 5.  
**Caption** — “Figure 7. Temporal similarity of sort order per tile.”  
**Replica** — 1040 × 311 px · ink_iou **0.9383** · mae **2.68**（RGB 通道范围 0–255）。

## 适用原文场景 · When to Use

当论文以“即使在分布尾部，变化幅度仍然很小”支撑复用主张时，可用此图并排比较各场景的高分位数。本文比较同一 tile 内 Gaussian 在相邻帧的排序位置。每个 tile 包含数千个 Gaussian，而六个场景中最高的第 99 百分位位移仅为 31 个位置，出现在 Lighthouse。这个数量级为利用帧间排序相似性、减少冗余更新提供了依据。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 相邻帧之间排序位置的变化 | 纵轴 Order Difference，以排序位置数为单位，各柱共享零基线 | `LAYOUT["frame"]`、`TOPS` |
| 六个实验场景 | 横轴每组一个场景，场景名称位于柱组下方 | `SCENES` |
| 第 90、95、99 百分位 | 每组从左到右并列三柱，由浅绿至深绿，右上角图例给出对应关系 | `SERIES`、`PALETTE` |
| 跨场景最高的第 99 百分位位移为 31 | Lighthouse 的深绿柱略高于 30 网格线，可与其他五组直接比较 | `SCENES` 中 Lighthouse 的第三个数值 |

## 可迁移改造点 · Adaptation Guide

- 在 `SCENES` 中替换场景名、横轴位置、柱边界和三个分位数值。当前数值按参考图柱高重建，Lighthouse 的 31 也由正文确认。
- 更换量纲时，在 `draw()` 中更新轴标题、刻度值和比例尺上限，调整 `LAYOUT` 中的边框与刻度坐标。将 `TOPS` 置空即可使用线性映射。现有表用于复现参考图中的柱顶像素位置。
- 用 `SERIES` 和 `PALETTE` 同步更新分位数名称、柱色与图例色。字体由 `FONTS` 控制。新标签默认按字体间距排版，更换字体时可清空 `LABEL_OFFSETS`。

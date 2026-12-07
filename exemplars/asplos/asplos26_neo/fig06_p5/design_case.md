# 多场景保留率累积分布 · Multi-scene retention CDF

**论文 / Source**　*Neo: Real-Time On-Device 3D Gaussian Splatting with Reuse-and-Update Sorting Acceleration*, ASPLOS 2026，图 6，第 5 页。

**原图注 / Caption**　“Figure 6. Temporal similarity of assigned Gaussian per tile.”

**复刻指标 / Fidelity**　1037 × 450 px，ink_iou = 0.9188，mae = 3.14。

## 适用原文场景 / When to Use

当论文用“至少多少比例的样本达到某一保留率”来论证复用机会时，可将各场景的累积分布放在同一坐标系中。本文的样本单位是 tile。比较相邻两帧后，作者发现六个场景中均有超过 90% 的 tile 保留了上一帧超过 78% 的高斯，为复用已排序的高斯表提供了依据。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 相邻帧中同一 tile 共享的高斯比例 | 横轴由左向右从 1.00 降至 0.70，左端代表完全保留 | `LAYOUT["x_range"]`、`X_TICKS` |
| 达到给定保留率的 tile 占比 | 压低横轴阈值，累计纳入的 tile 增多；纵轴从 0 升至 1 | `SERIES` 中每个点的第二个值、`Y_TICKS` |
| 六个真实场景 | 每个场景对应一条独立实线，右下角的双列图例按颜色对照 | `SERIES`、`PALETTE`、`LEGEND_COLUMNS` |
| 各场景均有较高的时间相似性 | 从横轴 0.78 向上读取各线高度，可检验累计占比是否越过 0.90 | 共用的 `project()` 坐标变换和网格 |
 
## 可迁移改造点 / Adaptation Guide

1. 将新实验各组的观测值按保留率从高到低累积，把（阈值，达到该阈值的样本占比）写入 `SERIES`。使用通常的“小于等于阈值”CDF 时，同步改用递增横轴。
2. 修改 `AXIS_TITLES`、`X_TICKS`、`Y_TICKS` 和 `LAYOUT` 中的轴范围，让单位与数据一致。
3. 在 `PALETTE` 和 `LEGEND_COLUMNS` 中使用相同的组名。根据新曲线的空白区域调整 `LAYOUT["legend"]` 的位置和大小，保持关键分位点可见。

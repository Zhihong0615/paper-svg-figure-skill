# 双速率线性增长图 · Two-rate scaling plot

**论文来源**　*Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs*，FPL 2026，图 2。

**Caption**　“The single-connection bitmap size increases linearly with bandwidth and maximum RTT.”

**复刻指标**　745 × 437 px，ink_iou = 0.9004，mae = 2.24。

## 适用原文场景 · When to Use

当原文需要说明两个因素如何共同扩大资源需求时，可以选取一个因素的两个典型值，沿另一个因素作图。本文中，接收端需要用位图覆盖一条连接上的全部在途数据包。带宽固定时，RTT 越长，位图越大；RTT 固定时，提高带宽会按相同比例增加位图容量。两条线把这两种增长放在同一幅图中，为后文讨论 FPGA 片上存储压力提供依据。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 最大往返时延决定在途窗口的时间跨度 | 横轴为 RTT，范围 5–25 ms | `LAYOUT["x_ticks"]`、`xcoord()` |
| 单条连接需要维护的位图容量 | 纵轴用 KiB 表示容量，两条直线的斜率表示每增加 1 ms 所需的额外容量 | `ycoord()`、`SERIES` 中的 KiB/ms |
| 400 Gbps 与 1.6 Tbps 两种工作条件 | 绿色圆点与蓝紫色方点分别标记两条线，图例复用相同标记 | `PALETTE`、`mark()`、`draw_legend()` |
| 固定带宽，RTT 从 5 ms 增至 25 ms | 横向虚线双箭头标出时延跨度，5× 表示端点时延之比 | `latency-ratio` 标注组 |
| 固定 RTT，带宽增至四倍 | 25 ms 处的纵向双箭头连接两种容量，4× 表示容量之比 | `bandwidth-ratio` 标注组 |

## 可迁移改造点 · Adaptation Guide

1. 修改 `SERIES` 中两种工况的名称、斜率、颜色键和标记形状，按斜率由小到大排列。此图的斜率由原图几何估算；迁移时应代入新论文的模型或数据。
2. 在 `LAYOUT` 中设置刻度、绘图区、纵轴零点和缩放系数，在 `draw_axes()` 中更新轴标题及单位。用 `MARK_EVERY_MS` 控制标记间隔。
3. 两个倍率由横轴端点及两条斜率自动计算。若新模型含截距，纵向倍率应改用同一横坐标处的两个实际纵值之比。

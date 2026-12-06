# 分组四元组吞吐量折线图 · Throughput by quartet class

**论文来源 / Source**　*SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry*, FPGA ’26，Figure 10。

**原图注 / Caption**　“Average throughput comparison between SORCERI, libint on 64-core CPU, libintx on an A40 GPU, and best previous FPGA design.”

**复刻指标 / Fidelity**　1009 × 508 px，ink IoU **0.9571**，MAE **1.09**。曲线数值由论文图中的矢量顶点换算，并按四位小数保存。

## 适用原文场景 / When to Use

当性能分析既报告平均加速比，又解释优势出现在哪些负载类别时，可按相同类别顺序对齐各实现的吞吐量。本文报告 SORCERI 相对 CPU、A40 GPU 和 SERI 的平均加速比分别为 1.50×、0.96× 和 1.57×。读者可以逐类核对，例如在 [dd|dd] 处黑色圆点高于其余三个标记。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 控制项 |
|---|---|---|
| 同一 quartet class 上四种实现的平均吞吐量 | 同一横坐标放置四个标记，纵轴共用 0–50 Primitive GERIS 刻度 | `VALUES`、`x_at()`、`y_at()` |
| 本文 FPGA 设计 SORCERI 与既有 FPGA 设计 SERI | 黑色实线配圆点，红色虚线配倒三角 | `STYLES`、`marker()` |
| 64 核 CPU 上的 libint 与 A40 GPU 上的 libintx | 蓝色点划线配叉号，绿色点线配三叉标记 | `STYLES`、`series()` |
| 21 个离散 quartet classes | 等距排列，以六个代表性类名标出位置 | `TICKS`、`axes()` |
| 按 μ 划分的三个类别组 | 顶部标出各组范围，两条灰色点线穿过绘图区 | `HEADINGS`、`DIVIDERS`、`headings()` |

**测量口径 / Timing scope**　SORCERI 的计时包含结果 ERI 回传主机，论文中的 SERI 与 A40 GPU 基准排除了 PCIe 传输。引用跨平台差距时，应在配文中保留这一区别。

## 可迁移改造点 / Adaptation Guide

1. 在 `VALUES` 中按同一类别顺序填写各实现的吞吐量，每行保持等长。在 `STYLES` 中为每个实现设置颜色、线型、标记和图例位置。
2. 用 `TICKS` 选择要显示的类名。将 `DIVIDERS` 设在相邻类别索引的中点，同步调整 `HEADINGS` 的标签和 `headings()` 的边界短线。
3. 用 `LAYOUT` 修改画布、绘图区与纵轴上限，在 `axes()` 中更新单位和刻度间隔。颜色与字体分别由 `PALETTE` 和 `FONTS` 控制。

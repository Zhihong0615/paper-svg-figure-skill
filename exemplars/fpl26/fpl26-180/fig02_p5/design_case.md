# 分层延迟散点与回归趋势 / Latency crossover by level

**论文来源 / Source**　*FPGA Acceleration of Fully Homomorphic Encryption with Adaptive Key Switching*，FPL 2026，第 5 页，图 2。

**原图题 / Caption**　“Fig. 2. Performance trade-off between HKS and KLSS across Ct levels”

**复刻验证 / Fidelity**　1083 × 436 px，ink_iou = 0.9317，mae = 0.91（RGB 通道范围 0–255）。

## 适用原文场景 / When to Use

当论文主张“方法的相对性能随工作条件改变”时，可在每个条件下比较两种方法的纵坐标。本例中，ℓ = 25 时 HKS 的蓝点较低。到 ℓ = 26，蓝点跃升至 KLSS 的橙点上方。读者可直接找到逐级延迟的优劣转换，再用回归线比较整体增长趋势。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中如何阅读 | 代码中的编码 |
|---|---|---|
| 密文乘法层级 ℓ | 横轴从左到右递增，每个整数层级对应一对点 | `x(level)`，层级 1–38 |
| 两种密钥切换方法的建模延迟 | 同层级下，较低的点表示所需时钟周期较少 | `LATENCY`、`y(cycles)`，HKS 蓝色，KLSS 橙色 |
| 高层级下 KLSS 在 ModUp 中处理的 limb 较少 | 高层级区间橙点低于蓝点，两点的垂直距离表示周期差。limb 数量由正文解释 | `plot()` 中独立的圆点组保留各层级的差异 |
| 延迟随层级变化的整体趋势 | 深蓝二次回归线和深橙线性回归线约在 ℓ = 30 相交。逐级选型可读同一横坐标上的两个圆点 | `REGRESSION` 与四项图例 |

## 可迁移改造点 / Adaptation Guide

- 替换 `LATENCY` 中两个方法的周期序列，按层级从小到大排列。对新数据重新拟合，将常数项、一次项、二次项写入 `REGRESSION`，自变量为 ℓ − 1。
- 调整 `LAYOUT` 中的坐标原点、单位间距与绘图区边界，同步更新 `axes()` 的刻度范围及 `AXIS_LABELS` 的变量名和单位。
- 用 `PALETTE` 保持同一方法的点与线色相一致。可在 `FONTS` 调整字号，在 `LAYOUT` 调整图例位置、宽度与点半径。

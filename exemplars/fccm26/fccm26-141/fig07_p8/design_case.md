# 离散参数扫描与单层基线 / Discrete parameter sweep with single-level baselines

**论文来源 / Source**　*Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration*, FCCM 2026, Fig. 7.

**原图注 / Caption**　“Fig. 7. Pyramidal level scaling with 𝐷𝑧∈[32, 64]. After a certain minimum, extra-level overhead exceeds the pyramidal benefits, worsening performance.”

**复刻验证 / Fidelity**　1032 × 326 px，ink_iou = 0.9217，mae = 1.18。

## 适用原文场景 / When to Use

当原文需要回答“增加多少层后，配准反而变慢”时，可将每个实测层数画成一个点，并保留单层配准的水平基线。读者可以分别找到延迟最低的配置和多层方案失去基线优势的位置。本例蓝色点在第 4 层最低，第 5 层开始回升，但第 5 层仍低于两条基线。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 金字塔层数 | 横轴以整数等距排列，可见范围为 2–8 层 | `x(level)`、`draw_axes()` |
| 端到端延迟 | 纵向位置表示耗时，点越低，配准越快 | `y(latency)` |
| 子体积深度 D_z 取 32 或 64 | 同一层数共享横坐标，两组黑边圆点用蓝色和橙色区分。裁图中的图例文字不可见，颜色与具体深度的对应关系待查 | `SERIES`、`PALETTE` |
| 两种深度各自的单分辨率配准耗时 | 蓝色虚线和红色点线分别横跨绘图区，高度固定 | `BASELINES` |
| 额外数据传输和配准阶段带来的开销 | 高层数处圆点上移，读者可比较延迟增幅。开销机制由正文解释 | `SERIES` 中各层的观测值 |

## 可迁移改造点 / Adaptation Guide

- 用新实验的逐层测量值替换 `SERIES`，用对照实验的耗时替换 `BASELINES`。本副本的数值由可见点位反算。
- 改变层数范围时，同步调整 `draw_grid()`、`draw_axes()` 的刻度和 `draw_data()` 的起始层数。通过 `LAYOUT` 的坐标原点、步长、轴标题及圆点半径调整构图。
- 用 `PALETTE` 和 `FONTS` 控制颜色和字体。复刻保留原图左侧和顶部的裁切。制作完整新图时可调整 `LAYOUT["crop"]` 与画布边距，并用已核实的实验条件补全图例。

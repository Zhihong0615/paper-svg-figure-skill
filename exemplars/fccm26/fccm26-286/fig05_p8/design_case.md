# 共享采样点的三方法性能曲线 · Performance versus momentum

**Paper** — *HGQ-LUT: Fast LUT-Aware Training and Efficient Architectures for DNN Inference*, FCCM 2026, Fig. 5, p. 8.

**Caption** — “Figure 5. Separation power at different particle momenta for the HGQ-LUT model compared to the prior works.”

**复刻精度** — 1005 × 540 px，ink_iou = 0.9213，mae = 1.92（0–255 色阶）。曲线数值由原图圆点中心反算，属于读图近似值。

## 适用原文场景 · When to Use

当论文声称新方法在一系列工况下持续优于基线时，共享横坐标的折线可以逐点检验该结论。本文固定训练参数 β = 10⁻⁷，在低于 10k LUT 的预算下部署单个模型。在七个粒子动量处，HGQ-LUT 的分离能力均高于传统重建，同时与离线 LSTM 仍有差距。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| 不同粒子动量 | 横轴单位为 GeV/c，三个方法共用七个采样位置 | `MOMENTA`、`x_position()` |
| Separation power | 纵坐标越高，分离能力越强；水平网格间隔 0.25 | `y_position()`、`draw_axes()` |
| 在线 FPGA 部署的 HGQ-LUT | 粗蓝实线与圆点突出被评估的模型 | `SERIES` 中的 `hgq` |
| Offline ML (LSTM) 与 Traditional | 红、黑虚线分别给出两个参照；同一动量下的垂直距离表示性能差 | `SERIES`、`draw_curve()` |
| 实现消耗 6813 LUT，满足资源预算 | 资源消耗由正文交代，蓝线表示该部署条件下的分离能力 | `SERIES` 中的蓝线数据 |

## 可迁移改造点 · Adaptation Guide

1. 在 `MOMENTA` 填入自变量采样值，在 `SERIES` 给每个方法填入等长的测量序列、名称、线宽和虚线样式。
2. 用 `LAYOUT` 调整图框、坐标比例、圆点和图例位置。修改量纲时，同步更新坐标转换函数的参考值及 `draw_axes()` 中的刻度和轴标题。
3. 用 `PALETTE` 与 `FONTS` 替换配色和字体。`LETTERING` 保存原图标题和图例的字距，新标签默认使用字体自身的字距。

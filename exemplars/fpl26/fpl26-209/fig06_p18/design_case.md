# 分面鲁棒性–效率权衡曲线 / Faceted robustness–efficiency curves

**Paper**　*ARMOR: Robust and Efficient CNN-Based SAR ATR through Model-Hardware Co-Design*, FPL 2026, Fig. 6.

**Caption**　“Fig. 6. Robustness-efficiency trade-off for pruned and quantized models. (Top row: MSTAR, Bottom row: FUSAR-Ship)”

**Replica verification**　1680 × 612 px · ink_iou **0.8868** · mae **3.85**.

## 适用原文场景 / When to Use

当论文声称“硬件引导的剪枝在降低推理成本的同时保持鲁棒性”，并给出多个剪枝配置的实测结果时，可用这种图展示该结论在哪些模型、数据集和优化目标下成立。沿同一条曲线向右读，资源用量或延迟逐渐降低；曲线近乎水平的区间表示鲁棒性变化较小，下弯处显示进一步压缩的代价。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| MSTAR 与 FUSAR-Ship 两个数据集 | 上、下两行各含四幅图；各行使用适合自身数值范围的纵轴 | `panel()`、`FRAMES`、`Y_GRID` |
| MACs、延迟、DSP 与 BRAM 四个优化目标 | 每列对应一个目标，横轴按各自基线的百分比从左向右递减 | `OBJECTIVES`、`X_GRID` |
| 三种 CNN 在同一目标下的表现 | 每个面板叠放三条曲线，图例将行内颜色对应到模型名 | `MODELS`、`PALETTE`、`KEYS` |
| 经微调、量化并在 FPGA 上评估的配置 | 一个圆点对应一个配置，横坐标表示成本，纵坐标表示鲁棒性。折线连接同一模型的相邻配置 | `SERIES`、`curve()`、`marker()` |

## 可迁移改造点 / Adaptation Guide

- **替换实验。** 更新 `OBJECTIVES`、`MODELS` 和数据集配色。`SERIES` 按行、列、模型组织，保存从原图量取的圆心像素坐标。迁移到新论文时，将实验值按各面板刻度线性换算为坐标，保留每个模型实际测量的点数。
- **调整刻度。** 联动修改 `X_GRID`、`Y_GRID` 和 `panel()` 的刻度值。每列可有不同的资源范围，跨行比较鲁棒性时应读取百分比刻度。
- **调整版面。** `LAYOUT` 和 `FRAMES` 控制画布及面板边界，`TEXT_LAYOUT` 指定文字基线，`KEYS` 指定图例框与示例线位置。更换术语或字体后，结合 `FONTS` 调整这些位置以容纳新标签。

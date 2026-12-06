# 双面板精度–资源 Pareto 前沿图 / Paired accuracy–resource frontiers

**Paper source**　*HGQ-LUT: Fast LUT-Aware Training and Efficient Architectures for DNN Inference*, FCCM 2026, Figure 2, p. 7.

**Caption**

> Figure 2. OpenML and CERNBox datasets. Pareto frontiers are plotted by connecting the points from the same work when available. Designs with circle markers use only LUTs, and designs with pentagon markers use both LUTs and DSPs. Our designs are marked as ”X” and use only LUTs. For NLA [2] and KANELE [22], we show the reproduced/corrected results in solid points and the originally reported results in transparent points.

**Replica metrics**　1090 × 567 px · ink_iou **0.9511** · mae **1.45**（RGB 通道，0–255）。

## 适用原文场景 / When to Use

当段落声称一种设计在多个数据集上改善了精度与硬件资源的权衡，并指出优势随资源预算变化时，可用并排前沿图呈现证据。本文特别强调低 LUT 预算下的优势。在每个面板内，固定 LUT 数量向上比较可读出精度优势，固定精度向左比较可读出节省的 LUT 数量。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| OpenML 与 CERNBox 上的 HLF JSC 模型 | 左右各一面板，分别读取纵轴刻度 | `SAMPLES`、`LAYOUT`、`panel()` |
| LUT 用量跨越多个数量级，精度以百分数表示 | 横轴每十倍等距，纵轴线性；同一面板内越靠左上越优 | `panel()` 中的对数横轴与线性纵轴刻度 |
| 同一工作提供多个前沿设计点 | 按资源用量连接该方法的前沿点，单个设计保留为散点 | `series()`、有序的 `SAMPLES` |
| HGQ-LUT 与既有方法的比较 | 蓝色叉号与实线标记本文设计，颜色与共用图例标识各方法 | `PALETTE`、`symbol()`、`LEGEND` |
| 仅 LUT 或 LUT 与 DSP 混合实现 | 圆形表示仅 LUT，五边形表示同时使用 DSP；本文的叉号也属于仅 LUT | `PENTAGONS`、`symbol()` |
| NLA、KANELE 的原报值与复现或校正值 | 半透明标记表示原报值，同色实心标记表示复现或校正值 | `SAMPLES` 中的星号后缀与 `series()` 的透明度 |

## 可迁移改造点 / Adaptation Guide

1. **替换数据。** 本副本的 `SAMPLES` 记录从图中量取的像素中心。迁移到有原始数表的新论文时，按面板标定换算坐标。当前换算为 `x = origin + decade × log10(LUT / 1000)`、`y = 295.3 − (accuracy − low) × yscale`，参数取自 `LAYOUT`。按资源用量递增排列每条前沿。
2. **替换方法。** 在 `PALETTE`、`PENTAGONS` 和 `LEGEND` 中同步更新颜色、硬件分类与图例名称，在 `series()` 中指定需要连线的方法。
3. **调整版式。** 修改 `LAYOUT` 中的面板边界和图例列位置，用 `LEGEND_BASELINES` 和 `LEGEND_CENTERS` 调节文字与符号的行对齐，用 `FONTS` 调整字号。

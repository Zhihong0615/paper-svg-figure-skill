# 双面板精度–资源散点图 / Faceted accuracy–resource scatterplot

**论文出处**　Chang Sun et al., *HGQ: High Granularity Quantization for Real-time Neural Networks on FPGAs*, FPGA ’26, Figure 6.

**Original caption**　“Accuracy versus LUT consumption of the HLF JSC models on the OpenML and CERNBox datasets. Designs with circle markers use only LUTs for logical operations, while designs with pentagon markers use both LUTs and DSPs. Our designs are marked as "X", and uses only LUTs.”

**复刻指标**　987 × 952 px，ink_iou = **0.9075**，mae = **1.55**（RGB 通道范围 0–255）。

## 适用原文场景 / When to Use

当结果段落讨论“在相近准确率下，哪种实现占用更少的 FPGA 查找表”时，可将表格中的每种配置画成一个点。本文 §5.3.1 比较 HGQ 与量化神经网络、决策森林和符号模型。读者可在同一面板内沿水平方向比较资源用量，也可在给定 LUT 预算下沿竖直方向比较准确率。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 代码入口 |
|---|---|---|
| 两个 HLF JSC 数据集 | OpenML 在上，CERNBox 在下，各自采用适合数据范围的刻度，共用方法图例 | `PANELS`, `draw_panel()` |
| LUT consumption | 横坐标为 LUT 数量，每个主刻度相差十倍 | `Panel.x()`, `axes()` |
| 分类准确率 | 纵坐标为线性百分比，位置越高表示准确率越高 | `Panel.y()` |
| 同一方法的多个实现配置 | 每个表 2 配置对应一个点，同一方法在两个面板中使用同一颜色 | `DATA`, `PALETTE` |
| 逻辑运算所用硬件 | 基线方法中，实心圆表示仅用 LUT，正五边形表示同时使用 LUT 和 DSP | `PENTAGONS`, `symbol()` |
| 本文 HGQ 的精度与资源权衡 | 黑色 × 表示仅用 LUT 的 HGQ 配置，后绘制使重叠处的 × 仍可辨认 | `DATA` 中的 `Ours`, `symbol()` |

## 可迁移改造点 / Adaptation Guide

1. 在 `DATA` 中按数据集和方法填写 `(LUT 数量, 准确率百分比)`。在 `PALETTE` 中指定方法颜色与图例顺序，在 `PENTAGONS` 中登记使用 DSP 的基线方法。
2. 在 `PANELS` 中设定绘图区边界、横轴参考值与每十倍用量的像素宽度，以及纵轴每个百分点的像素高度。各面板刻度独立，跨面板比较时应读取刻度值。
3. 通过 `LAYOUT` 调整画布、标记尺寸和图例间距，通过 `FONTS` 调整字体。`LABEL_SPACING` 保存原图标签的字距校准，新标签可直接使用字体默认字距。

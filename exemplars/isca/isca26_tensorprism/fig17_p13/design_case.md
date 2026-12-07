# 分层面积构成图 · Hierarchical area breakdown

**论文 / Source**　*TensorPrism: Rethinking Sparse High-Order Tensor Acceleration via Co-Occurrence Graph*, ISCA 2026, p. 13.  
**图注 / Caption**　“Fig. 17. Area breakdown of TensorPrism Accelerator.”  
**复刻指标 / Fidelity**　997 × 323 px，`ink_iou = 0.9671`，`mae = 1.57`。

## 适用原文场景 / When to Use

当段落先报告整机面积分配，再进入子系统解释主要开销时，可将各层级并排。每个圆的分母由下方标题指定。读者可从 PE 阵列的整机面积占比读到收缩引擎内部的存储占比，理解设计为何为时间复用配置大量本地存储。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | 对应代码 |
|---|---|---|
| 全局缓冲占整机面积 50.0%，PE 阵列占 46.6% | (a) 右半圆与左侧大扇区直接标数，顶部图例给出部件名 | `PANELS[0].shares`、`draw_legend` |
| CoG 调度器仅占整机面积 1.9% | 顶部窄扇区用虚线连接外置百分比框 | `PANELS[0].outside` |
| PE 内部的计算部件主导面积开销 | (b) 将分母切换为 PE 阵列面积，“Contr. Eng. & MAG” 占 86.7% | `PANELS[1].names`、`draw_pie` |
| 收缩引擎中，本地缓冲与寄存器占 77.4%，MAC 占 15.1% | (c) 两个大扇区分别编码存储与运算面积，0.1% 的 Feed Unit 使用外标 | `PANELS[2].inside`、`PANELS[2].outside` |

**数据口径。** 正文给出的 Contraction Engine 数值为 86.2%，图 (b) 将 Contr. Eng. 与 MAG 合列为 86.7%。复刻采用原图的名称和数值。该面板四项合计 100.1%，绘图时按合计值归一化扇区角度，文字保留原图的一位小数。

## 可迁移改造点 / Adaptation Guide

- 在 `PANELS` 中替换每层的 `caption`、`names` 和 `shares`，明确该层分母。各面板有独立图例，同一颜色可在不同层级代表不同部件。
- 用 `center`、`radius`、`legend_edges` 和 `swatch_x` 布置面板。将较大项排在前面，用 `inside` 指定内标位置，再用 `outside` 指定其余项的外框中心横坐标和引线端点。
- 在 `PALETTE` 和 `COLORS` 中调整扇区与图例共用的配色，在 `FONTS`、`LAYOUT` 中调整字号、画布、图例行距和外框尺寸。运行 `python3 draw.py` 重新生成 SVG。

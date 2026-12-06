# 资源预算下的激活投影比较 · Budget-faceted PCA scatterplot

**论文来源**　*RQP: Resource-Oriented Quantiser Pruning for Neural Networks on FPGAs*，FPL 2026，Fig. 3，第 2 页。

**Original caption**

> Fig. 3. 2D PCA visualisation of the first-layer forward activation features for models of different sizes. At high resource budgets, the early layers primarily serve as feature extractors, while at low resource budgets, part of the classification function moves to earlier layers.

**复现指标**　990 × 368 px，ink_iou **0.9426**，mae **1.20**。点坐标来自论文 PDF 中的矢量标记中心。

## 适用原文场景 · When to Use

当段落讨论模型压缩过程中某一层的功能如何演变时，可在几个代表性预算上并排展示该层的激活投影。本文指出，随 β 压力增大，模型逐渐缩小。按优化方向应从右向左读图，观察不同颜色的样本如何从共享的弯曲带逐渐聚集到不同区域。这一变化为作者关于分类功能前移的解释提供了定性依据。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 读图线索 | draw.py 实现 |
|---|---|---|
| 不同计算资源预算 | 从左到右为 400、6800、15000 EBOPs，面板下方直接标注预算 | `PANELS` 控制顺序、位置和标签 |
| 第一层前向激活特征的二维 PCA 投影 | 一个圆对应一个样本的位置，各面板采用相同的刻度范围 | `PCA_POINTS` 存储坐标，`draw_panel` 将坐标换算为圆心 |
| 早期特征表示随预算演变 | 高预算下多组样本共享 V 形带，低预算下面板左侧可见窄蓝簇，底部可见红簇 | 五组点保持固定配色与绘制顺序，半透明重叠显示局部密度 |
| 逐步压缩的中间模型 | 中间预算单独占一格，可观察两个端点之间的分布形态 | 6800 EBOPs 面板使用相同点径、纵横比和刻度 |

## 可迁移改造点 · Adaptation Guide

- **更换实验数据**　将新模型的激活投影按预算和样本组写入 `PCA_POINTS`，每组使用空格分隔的 `x,y` 坐标对。原图图注未给出颜色对应的类别名称，复用时按新实验的真实标签命名。
- **选择比较条件**　在 `PANELS` 中设置预算、绘图区尺寸和标题基线。调整面板数量时，同步修改 `main` 中的面板字母序列和 `LAYOUT["canvas"]`。
- **统一比较尺度**　根据新投影的数值范围调整 `LAYOUT["limit"]` 及 `draw_panel` 中的刻度序列。通过 `PALETTE`、`LAYOUT["radius"]` 和 `LAYOUT["opacity"]` 控制点群的可辨性，通过 `FONTS` 更换字体。

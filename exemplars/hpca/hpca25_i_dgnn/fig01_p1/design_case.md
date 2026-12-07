# 共享快照的三路算法对照 · Shared-snapshot pipeline comparison

**论文**　*I-DGNN: A Graph Dissimilarity-based Framework for Designing Scalable and Efficient DGNN Accelerators*, HPCA 2025, Fig. 1.

**原图注**　“Fig. 1. The illustrative example of (a) Recomputing graph algorithm, (b) Incremental graph algorithm, and (c) I-DGNN algorithm.”

**复刻验证**　1044 × 535 px，ink_iou **0.9471**，mae **3.03**。文字使用 Inter 和 Lato，残差主要位于字形和细线边缘。

## 适用原文场景 · When to Use

当一段论述比较多种算法如何处理同一次局部更新，尤其要解释每种算法需要读取、保留和重新计算哪些数据时，可采用这一构图。本文用共享快照固定问题，用三行输入卡片揭示中间数据开销，再将 GNN 与 RNN 的输出按列对齐，让读者沿同一条数据流比较方法。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 读者看到的证据 | 绘图入口 |
|---|---|---|
| 连续图快照之间的差异 | 左侧用红色突出节点 E 及相连边，用虚线圈关联 E 的输入特征。第三行再次圈出这一局部差异。 | `GRAPHS`、`SNAPSHOT_FEATURES`、`callout()` |
| 全图重算 | 第一行列出完整图结构和五行输入特征，随后进入标有 Layer 1–3 的 GNN。 | `FEATURE_CARDS["all-inputs"]`、`LANES` |
| 增量计算产生中间数据开销 | 第二行并排放置本次所需的部分输入与上一快照的中间特征，指出哪些数据需要跨快照保留。 | `active-inputs`、`previous-state` 两张特征卡 |
| 用邻接矩阵幂识别受影响的感受野，得到一次计算模型 | 第三行将差异和选中的输入连到单个 Fused Layer。图中画出筛选后的计算路径，矩阵幂是正文给出的筛选机制。 | `selected-inputs`、`LANES` 中的 `one-pass`、`kernel()` |
| 保持跨快照时序关系的数学等价性 | 三行都以 GNN 输出特征、RNN Kernel、最终特征收尾。相同的颜色与列顺序使输出可以逐行对照。 | `feature_card()`、`LANES` 的 RNN 方框和蓝色箭头 |

## 可迁移改造点 · Adaptation Guide

1. **更换输入实例。** 在 `GRAPHS` 中改节点和边，在 `SNAPSHOT_FEATURES` 中改特征行。让差异标记沿用同一节点颜色，便于读者从快照追踪到计算路径。
2. **更换比较方法。** 在 `LANES` 中配置各行的卡片、箭头、核边界、循环与层条，在 `FEATURE_CARDS` 中定义各阶段需要的数据。将各方法共有的输出放在相同列，以突出输入依赖与处理步骤的变化。
3. **调整版面和标注。** 在 `LAYOUT` 中调整画布和虚线面板，在 `PALETTE`、`FONTS` 中调整配色和字体。各面板文字集中在 `LABELS` 中。替换文案时可省略该条目的末尾字形位置列表，使用字体自然排版。

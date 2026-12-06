# 目标预算邻域散点分面图 · Near-target exploration

**来源 / Source**　*RQP: Resource-Oriented Quantiser Pruning for Neural Networks on FPGAs*，FPL 2026，Fig. 5。

**原图注 / Caption**

> Fig. 5. Near-target exploration under different EBOP budgets on the CERNBox and OpenML datasets. Each point denotes a validation record collected during training, where the horizontal axis is the EBOPs offset from the target budget and the vertical axis is the validation accuracy. Blue, green, and red points correspond to HGQ with 200k epochs, HGQ with 6k epochs, and the proposed method, respectively.

**复现指标 / Verification**　2015 × 893 px，ink_iou = 0.9250，mae = 3.01。

## 适用原文场景 / When to Use

适用于同时讨论“搜索覆盖了哪些资源配置”和“这些配置达到什么精度”的实验段落。本文比较两个数据集上的 JSC 分类任务，观察双向 β 调度能否在目标预算附近收集更密集的验证记录，以及解除 β 锁定后，有限训练预算内能否发现精度更高的前沿点。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| CERNBox 与 OpenML | 左右各一组 2 × 2 面板，中央点线分隔，组名置底 | `main`、`PANELS` |
| 各实验的目标 EBOP 预算 | 面板标题给出预算，横轴显示相对目标的偏差，灰色虚线标出零偏差 | `TITLES`、`draw_axes` |
| 训练期间的一次验证记录 | 一个圆点；横向位置为 EBOPs 偏差，纵向位置为验证精度。各面板有独立精度刻度 | `RECORDS`、`draw_panel` |
| HGQ 200k、HGQ 6k、RQP | 蓝、绿、红区分三种训练设置，点的聚集程度呈现采样分布 | `PALETTE` 中的 `hgq_long`、`hgq_short`、`rqp` |
| 段落讨论的较优前沿点 | 黑边红星突出一个高精度配置。原图注未说明选星准则 | `PANELS`、`draw_star` |

## 可迁移改造点 / Adaptation Guide

1. 用新实验的逐次验证记录替换 `RECORDS`。每对数值依次为“实际资源量减目标预算”和“验证精度”。本复现的数值由论文 PDF 矢量标记中心换算而来，精度受出版图限制。
2. 在 `PANELS` 中调整预算、面板原点、纵轴刻度与标星位置，在 `TITLES` 中设置标题位置。按新刻度更新 `GRID` 的网格线中心与线宽。
3. 用 `LAYOUT` 调整画布、面板和标记尺寸，用 `PALETTE` 与 `FONTS` 统一配色和字体。若改变横轴范围，在 `draw_axes` 和 `draw_panel` 中同步调整刻度和数据坐标变换，并更新 `main` 中的轴名与数据集组名。

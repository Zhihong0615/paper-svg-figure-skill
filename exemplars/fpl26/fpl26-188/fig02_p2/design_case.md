# 逐层延迟与稀疏度 / Layer-wise latency and sparsity

**图式 / Archetype**　双轴分组柱线图，以柱间弧形箭头标注相对延迟变化。

**论文 / Source**　*ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression*，FPL 2026，Fig. 2。

**原图注 / Caption**

> Fig. 2: Layer-wise latency and sparsity analysis of VGG11 on CIFAR-10 under direct-coded SNN inference. Static CIFAR-10 images are encoded by the first layer into spike events.

**复现指标 / Fidelity**　1085 × 458 px，ink_iou = 0.9594，mae = 1.67。

## 适用原文场景 / When to Use

当段落先解释两种计算方式的成本来源，再逐层报告性能差异时，可用此图式。本文中，TConv 的计算量由空间尺寸和通道数决定，EConv 的计算量随活跃事件数变化。读者可在同一层比较两根柱的绝对延迟，再从右轴读取该层的输入稀疏度。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | 对应实现 |
|---|---|---|
| VGG11 在 CIFAR-10 上直接编码推理，首层将静态图像编码为脉冲事件 | 横轴依次排列 Conv 0 至 Conv 7，末尾单列 Avg.；数据集与编码方式由图注交代 | `LAYERS` 的顺序、`Layer.label` |
| TConv 与 EConv 的逐层执行延迟 | 每组左蓝、右橙，两根柱从共同零点起算，左轴以百万周期为单位 | `Layer.tconv`、`Layer.econv`、`pixels_per_mcycle` |
| 同层采用 EConv 后节省的周期 | 弧形箭头连接两柱顶部，负百分数表示相对 TConv 的变化，例如 Conv 5 为 −94% | `arrow()`、`series()` 中的 `change` |
| 各层输入的稀疏度 | 黑色圆点对准每组中线，折线连接相邻组，数值读取右侧百分比轴 | `Layer.sparsity`、`pixels_per_percent` |

## 可迁移改造点 / Adaptation Guide

1. 在 `LAYERS` 中替换层名、两种方法的周期数与稀疏度。Avg. 行填入新论文采用的汇总值，该行的变化率由两个汇总周期数计算。
2. 用 `LAYOUT` 调整柱宽、组距、基线和两轴比例，并在 `axes()` 中设置刻度与单位。逐层调整 `note_dx` 和 `note_dy` 可使百分比避开折线。
3. 在 `PALETTE`、`FONTS` 与 `legend()` 中更新配色、字体和图例名称。运行 `python3 draw.py` 生成 SVG。

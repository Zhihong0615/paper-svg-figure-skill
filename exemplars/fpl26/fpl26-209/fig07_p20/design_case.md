# 跨架构的鲁棒性–延迟权衡曲线 · Robustness–latency small multiples

**论文来源 / Source**　*ARMOR: Robust and Efficient CNN-Based SAR ATR through Model-Hardware Co-Design*，FPL 2026，图 7，§6.5。

**原图注 / Caption**

> Fig. 7. Robustness-latency trade-offs achieved by pruned models with and without guidance from hardware performance modeling. Experiments use MSTAR dataset. (Left: Attn-CNN, Middle: AlexNet, Right: Two- Stream)

**复刻指标 / Fidelity**　1617 × 363 px，ink_iou = 0.8809，mae = 2.91（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当论文声称某种优化方法能在相同推理延迟下保留更高的鲁棒性，且优势随剪枝加深而扩大，可按模型架构并列绘制两条实测曲线。本例使用 MSTAR 数据集，两种方法均无额外微调。比较时先选定一个面板和延迟，再读取两条曲线的纵向差距。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应代码 |
|---|---|---|
| Attn-CNN、AlexNet、Two-Stream | 由左到右分为三幅，架构名称由图注给出 | `PANELS` 的顺序和 `name` |
| 以延迟为优化目标 | 横轴单位为千周期，向右延迟降低；各架构的范围不同 | `xticks`、`X_TITLE` |
| 保留对抗鲁棒性 | 纵轴为百分比，越高越好；三幅的范围分别为 60–80%、20–80%、40–90% | `yticks`、`draw_panel()` |
| 仅按显著性剪枝 vs. 硬件性能模型指导剪枝 | 蓝色表示前者，橙色表示后者；每个圆点对应一个剪枝配置，线段连接相邻配置 | `saliency`、`guided`、`METHODS`、`plot_series()` |
| 激进剪枝下的差异 | 在较低延迟区间，蓝线下降更陡；右图保留了同一延迟下鲁棒性继续下降的垂直线段 | 两组有序坐标及其中重复的横坐标 |

## 可迁移改造点 / Adaptation Guide

- **实验数据**　替换 `PANELS` 中的两组点。本复刻保存的是量取的画布坐标。迁移实测数据时，将延迟和鲁棒性分别从首末刻度线性映射到 `frame` 的左右、上下边界，并保留实验配置顺序。
- **量程与单位**　同时更新 `xticks`、`yticks`、内部网格位置 `xgrid`、`ygrid` 和 `X_TITLE`。跨面板比较绝对差值时，按各自的百分比刻度读数。
- **版式与外观**　用 `legend`、`keys` 和 `key_baselines` 把图例放入无数据区域。`PALETTE` 控制方法配色，`LAYOUT` 控制画布、线宽和点径，`FONTS` 控制字体。

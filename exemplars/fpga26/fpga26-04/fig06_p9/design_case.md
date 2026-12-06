# 四因素资源消融折线图 · Four-factor resource ablation

**论文来源 / Source**　*KANELÉ: Kolmogorov-Arnold Networks for Efficient LUT-based Evaluation*，FPGA ’26，图 6，JSC OpenML 基准。

**原图图注 / Caption**

> Figure 6: Ablation study of KANELÉ on the JSC OpenML benchmark demonstrating trade-offs between accuracy, pruning, and resource usage. (a) Accuracy improves steadily as hardware resources scale up with LUT and FF usage growing at roughly the same rate. (b) LUT/FF usage scales roughly linearly with the number of unpruned edges. (c) LUT/FF usage scales linearly with hidden layer width, confirming a direct mapping from learned activation functions (edges) to resources. (d) Decreasing activation bitwidths reduces LUT resource usage exponentially, with diminishing returns observed below 6 bits.

**复现指标 / Final metrics**　2108 × 517 px，ink_iou = 0.9275，mae = 0.92（RGB 取值 0–255）。

## 适用原文场景 / When to Use

当论文逐项讨论模型设计选择如何影响两类硬件资源时，可为每项因素设置一个面板。读者可在同一设置下比较 LUT 和 FF 的用量，也可沿横轴观察资源成本的增长、下降及收益递减区间。各面板独立标定纵轴，跨面板比较绝对数量时须读取各自的刻度。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
| --- | --- | --- |
| FPGA 查找表与触发器用量 | 蓝色实线圆点表示 LUT，橙色虚线三角表示 FF。点标出实验配置，折线连接相邻配置。 | `series_line`、`marker`、`legend` |
| (a) 更高准确率伴随更高资源成本 | 横轴为实际准确率百分比，保留不等距采样。两条曲线在最高准确率处陡升。 | `PANELS[0]` |
| (b) 资源用量与未剪枝边数近似线性相关 | 横轴显示被剪去的边的百分比，因此两条曲线随剪枝率提高而向下。 | `PANELS[1]` |
| (c) 隐层加宽，学习到的边增加 | 宽度从 1 倍增到 64，在线性横轴上以不等距点呈现，两类资源近似线性增长。 | `PANELS[2]`、`scale` |
| (d) 量化降低 LUT 成本，低于 6 bit 后节省量减小 | 横轴从 12 bit 递减至 2 bit。线性纵轴显示前期的大幅下降和后期趋平。 | `PANELS[3].reverse` |

## 可迁移改造点 / Adaptation Guide

- 在 `PANELS` 中替换因素名、采样位置 `x` 和对应的 `lut`、`ff` 计数。三个序列按实验配置一一对齐，`xticks` 与 `yticks` 控制显示刻度。
- 用 `reverse` 指定横轴方向，用 `legend_right` 将图例移到数据较稀疏的一侧。
- 在 `LAYOUT` 中调整画布、面板尺寸与间距，在 `PALETTE` 和 `FONTS` 中统一配色、字体和字号。运行 `python3 draw.py` 重新生成可编辑 SVG。

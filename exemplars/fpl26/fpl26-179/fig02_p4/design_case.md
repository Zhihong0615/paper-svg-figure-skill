# 离散加载周期热图 · Feature loading order by cycle

**论文**　*CascadeLUT: Information-Ordered Streaming Inference for Bandwidth-Constrained FPGAs*，FPL 2026，Fig. 2，p. 4。

**原图注**　“Fig. 2: MNIST feature loading order by cycle. Colored features are loaded by the model; gray features are truncated.”

**复现指标**　951 × 785 px，ink_iou = 0.9890，mae = 1.28（RGB 通道范围 0–255）。

## 适用原文场景 · When to use

当论文解释模型学到的特征读取顺序，且特征位置具有空间意义时，可将每个特征的周期编号放回原始网格。本例中，读者可以直接观察前两个周期读取的像素集中在 MNIST 图像的哪些位置，以及哪些区域因截断而被略过。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | 对应实现 |
|---|---|---|
| MNIST 像素位置 | 28 × 28 网格，每格对应一个原始像素。第 0 行在顶部，第 0 列在左侧。 | `CYCLE_MAP[row][col]`、`heatmap()` |
| 学习到的加载顺序 | 周期编号决定单元格的填色。右侧离散色条由下向上列出 Cycle 0–6。 | `PALETTE`、`colorbar()` |
| 模型实际加载的特征 | 蓝色表示 Cycle 0，橙色表示 Cycle 1，两组主要分布在中心。 | `PALETTE["cells"]` 的前两项 |
| 截断的特征 | Cycle 2–6 各用一级灰色，同时保留原定周期与空间位置。 | `PALETTE["cells"]` 的后五项及对应图例色块 |

## 可迁移改造点 · Adaptation guide

- **更换数据**　将新任务的周期编号按原始行列顺序写入 `CYCLE_MAP`。修改网格大小时，同步设置 `LAYOUT["x_edges"]` 与 `LAYOUT["y_edges"]`，每个方向的边界数比单元格数多一。
- **更换截断点**　在 `PALETTE["cells"]` 和 `PALETTE["legend"]` 中同步修改配色。若周期数改变，相应调整 `legend_edges`、`legend_ticks` 和 `legend_baselines`。
- **适配版面**　在 `LAYOUT` 中调整画布、刻度与标题位置，在 `FONTS` 中调整字体。若刻度间隔改变，同步更新 `heatmap()` 中的刻度数值。

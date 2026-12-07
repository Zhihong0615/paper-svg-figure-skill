# 共享百分比轴的分组柱状图 · Grouped efficiency comparison

**论文出处**　*TensorPrism: Rethinking Sparse High-Order Tensor Acceleration via Co-Occurrence Graph*，ISCA 2026，第 12 页，图 13。

**原图注**　“Fig. 13. Data reuse comparison of TensorPrism vs. prior works.”

**复刻验证**　992 × 322 px，ink_iou = 0.9836，mae = 1.17。柱高按原图刻度量取，数值为近似值。

## 适用原文场景 · When to Use

当实验段落先定义一个有共同分母含义的效率指标，再比较多种架构在不同工作负载上的表现时，可用此图。读者可在每个负载内比较架构间的差距，也可沿固定颜色跨负载阅读。例如，TensorPrism 在四组中均为最高柱，但在 nel1 上的复用效率明显低于 uber。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | 对应源码 |
|---|---|---|
| 片上实际复用次数占理论最大复用次数的百分比。理论上限按无限片上缓冲区中各输入、输出张量条目可被复用的次数计算 | 所有柱从零起，共享线性百分比纵轴，每 20 个百分点绘制一条参考线 | `DATA`、`LAYOUT["px_per_percent"]`、`draw_plot()` |
| uber、nel1、flkr、chcr 四个工作负载 | 四个等宽柱组，以竖线分组，在组中心标注名称 | `DATA` 的键及其顺序 |
| TensorPrism 与五种已有架构 | 每组以相同顺序排列六根柱，顶部图例给出颜色与架构的对应关系 | `SERIES`、`PALETTE`、`draw_legend()` |
| TensorPrism 的相对表现 | 每组最右侧的珊瑚粉色柱可直接与同组基线比较 | `SERIES[-1]`、`PALETTE["TensorPrism"]` |

## 可迁移改造点 · Adaptation Guide

- 更换基准测试时，更新 `DATA` 的键和各组百分比，组内数据顺序应与 `SERIES` 一致。
- 增减架构时，同步调整 `SERIES`、`PALETTE` 与图例色块起点 `LEGEND_X`。绘图区会根据工作负载数和架构数计算柱距。
- 更换指标时，在 `draw_plot()` 中更新纵轴标题和刻度范围，用 `LAYOUT` 调整单位高度、绘图区边界及柱宽比例。调整出版尺寸时，可通过 `FONTS` 分别设置标题、刻度、负载名称和图例字号。

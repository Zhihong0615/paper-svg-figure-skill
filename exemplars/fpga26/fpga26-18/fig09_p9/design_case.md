# 同尺度能效对照折线图 · Shared-scale efficiency comparison

**Paper source**  
*SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry*, FPGA ’26, Figure 9, p. 9.

**Original caption**  
“Figure 9: Energy efficiency comparison in primitive ERI equivalents per watt between SORCERI, libint on a 64-core CPU, libintx on an A40 GPU, and best previous FPGA design. Curves correspond to contraction degrees STO-4G/5G/6G.”

**Replica verification**  
1009 × 1295 px · ink IoU **0.9366** · MAE **1.72** on the 0–255 RGB scale.

## 适用原文场景 · When to use

当论文既要比较一种方法与多个基线的性能，又要说明差异如何随工作负载变化时，可为每个基线分配一个面板，在同一纵轴尺度上重复绘制主方法。本文报告 SORCERI 相对 CPU、GPU、SERI 的平均能效比分别为 5.96×、1.99×、1.16×。各面板展示每个积分四元组类别的绝对能效，因此读者也能看到局部差异，例如 SERI 在部分类别上的领先。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中编码 | 代码入口 |
|---|---|---|
| 每瓦功耗完成的 primitive ERI 等效计算量 | 三幅图共用线性纵轴，单位为 P. GERIS/W，便于跨平台比较同一类别的高低 | `y_at`、`axes` |
| SORCERI 对比 libint、libintx、前代 FPGA 设计 SERI | 每个面板重复 SORCERI 圆点实线；叉号点线表示当幅基线 | `PANELS`、`draw_series` |
| STO-4G、5G、6G 的单位功耗性能接近 | 金、红、蓝三条曲线保留相同横坐标；近乎重合直接体现收缩度的影响较小 | `DEGREES`、`PALETTE`、`SORCERI` |
| SERI 的 primitive ERI 基线 | 第三幅只画一条灰色叉号点线，并在图例中标作 Primitive | `SERI`、`legend` |
| 四元组类别与 μ 分组 | 横向依次排布 21 个类别，底部选择代表性标签；顶部 μ 标注与各面板的竖向虚线对应 | `TICKS`、`GROUPS`、`group_headings` |

## 可迁移改造点 · Adaptation guide

- **更换实验数据**　将主方法和各基线数据写入 `SORCERI`、`CPU`、`GPU`、`SERI`。同一索引应始终对应同一类别。副标题由 `PANELS` 控制。
- **调整类别与分组**　用 `TICKS` 选择标签索引，用 `GROUPS` 设置区间与组名。若改变分组数量或宽度，同步调整 `group_headings` 中顶部界标和文字的位置。
- **更换指标与版式**　修改 `LAYOUT` 内的零点、纵轴比例和面板间距，并在 `axes` 中更新刻度与单位。用 `PALETTE`、`FONTS` 统一图例和数据系列的样式。

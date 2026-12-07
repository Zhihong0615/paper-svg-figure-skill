# 工作负载分组的纹理柱状图 · Hatched grouped bar chart

**论文来源**　*Rethinking Tiling and Dataflow for SpMM Acceleration: A Graph Transformation Framework*，MICRO 2025，图 2。

**图注**　“Figure 2: Data reuse of traditional SpMM accelerators.”

**复刻结果**　1008 × 315 px，ink_iou = 0.9675，mae = 2.27。柱高按原图的百分比刻度还原。

## 适用原文场景 · When to use

当段落讨论不同 SpMM 加速器在不同稀疏工作负载上的数据复用效率时，可用同一组内的柱高比较架构，用跨组的相同纹理追踪同一架构。例如，WIKI 上五根柱子都接近或超过 60%，RED 上最高的一根仅约 20%。原文讨论的不规则稀疏性对 B 复用的限制，以及并行累加 C 的同步开销，为理解差异提供了背景；图中直接度量的是复用效率。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文或图中概念 | 读者如何读取 | 绘图实现 |
|---|---|---|
| PAP、WIKI、GAP、RED 及各自的 N | 每组是一种工作负载，组名下方的横轴标签同时给出规模 | 读取 `DATA` 每行的名称与 N，居中排在柱组下方 |
| 五种传统 SpMM 加速器 | 每组保持相同顺序，顶部图例用蓝色深浅和纹理标识架构 | `SERIES` 定义顺序与纹理，`swatch()` 同时绘制柱子和图例色块 |
| Reuse Efficiency (%) | 从共同零基线比较柱高，水平虚线辅助估读百分点差距 | `DATA` 中的百分比乘以 `LAYOUT["pixels_per_percent"]` |
| 同一架构在不同输入上的表现 | 越过竖向虚线，比较下一组中纹理相同的柱子 | 按 `group_step` 平移柱组，在组间留白处绘制分隔线 |

## 可迁移改造点 · Adaptation guide

- 替换工作负载时，修改 `DATA` 的名称、规模和值。每行的数值顺序须与 `SERIES` 一致。
- 替换架构时，同步修改 `SERIES`、`PALETTE` 和图例键的横坐标。图例与数据柱共用纹理生成函数。
- 更换指标时，更新纵轴标题、`ticks` 和 `pixels_per_percent`。组数或系列数变化时，调整 `group_step`、`series_step`、`bar_width` 与画布宽度，使相邻柱组保持可辨。

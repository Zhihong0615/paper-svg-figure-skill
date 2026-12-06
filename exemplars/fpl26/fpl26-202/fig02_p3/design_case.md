# 资源分区的半对数扩展性曲线 · Regime-shaded scaling plot

**论文来源 / Source**　*Design Rules for Extreme-Edge Scientific Computing on AI Engines*，FPL 2026，Fig. 2，p. 3。

**原图注 / Caption**

> Fig. 2. HLS4ML performance scalability. Performance is measured by Interval, i.e., the time between output batches in steady-state execution. A smaller Interval indicates higher throughput and thus better performance. In the resource-abundant regime, HLS4ML can fully parallelize the design, so Interval remains nearly constant while resource consumption increases with workload sizes. In the constrained-resource regime, arithmetic units must be time-multiplexed with a reuse factor, thereby reducing throughput and increasing the interval. AIE performance is also shown for reference.

**复刻验证 / Final metrics**　951 × 687 px，ink_iou = 0.9646，mae = 3.93。各点的数值由原图标记位置反推，为近似值。

## 适用原文场景 / When to Use

当段落的论点是“同一策略在资源充足时能维持吞吐量，资源受限后则随负载增大而退化”，可把多种策略画在同一坐标系中。读者能沿横轴找到曲线开始分离的网络规模，再用纵轴读出相邻批次输出间隔的倍数变化。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 对应视觉编码 |
|---|---|
| 合成全连接网络逐步扩大 | 横轴以等距类别展示九种网络形状，倾斜标签依次给出层数、输入宽度和输出宽度。 |
| 稳态输出间隔越小，吞吐量越高 | 纵轴采用以 ns 为单位的对数刻度。同样的垂直距离表示同样的间隔比值。 |
| PL 资源充足时可完全并行 | 浅绿色底带覆盖最小的三个网络配置，两条 HLS4ML 曲线在这里各自保持水平。 |
| Latency 策略较早遇到资源限制 | 第一条竖虚线位于 2x128x128。之后蓝线陡升，在 4x128x128 处结束。 |
| Resource 策略可在中等网络上折中 | 橙线在浅橙区逐步上升。第二条虚线位于 32x128x128，粉色区内最后一段上升更陡。 |
| 每个 tile 承担一层的 AIE 参考实现 | 深红线连接相同工作负载下的参考点，在较大网络上形成平台。 |

## 可迁移改造点 / Adaptation Guide

- 用新实验的有序配置替换 `NETWORKS`，将同单位的实测间隔填入 `SERIES`。某策略只测到中途时，在最后一个实测值结束该数组。
- 在 `REGIMES` 中设置每段首个配置的索引、色键和图例文字。背景带与分界线共用这些索引。
- 改写 `TITLE` 和 `main()` 中的轴标题。若量级范围改变，调整 `LAYOUT` 的 `y_min`、`decade_height` 和 `axes()` 的指数范围。
- 用 `PALETTE` 和 `FONTS` 控制配色与字号。长图例标签可通过 `LAYOUT["legend_width"]` 留足空间。

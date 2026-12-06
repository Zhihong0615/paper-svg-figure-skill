# 循环头重写的可重复应用 / Reapplicable loop-header rewrite

**来源**　*EagerlyElastic: Correct-by-Construction Eager Execution in Dynamically-Scheduled HLS*，FPGA ’26，Figure 4。

**Original caption**

> Figure 4: Rewrite D has a powerful property: it can be infinitely re-applied to a single loop header, as the initial circuit required can repeatedly occur. Each time the rewrite is applied, loop re-entry is eagerly executed an additional time. With enough eager execution, we can completely eliminate branch conditions as a bottleneck on loop pipelining.

**复刻指标**　1891 × 753 px，ink_iou = 0.9782，mae = 1.13（RGB 通道范围 0–255）。

## 适用原文场景 / When to use

当论点依赖于“局部结构满足规则 → 应用规则产生收益 → 局部结构再次出现”时，采用横向排列的状态图。本文先对照第一、三栏的循环头，确认抑制器已回到入口，再对照第二、四栏的控制电路，观察提前执行的循环重入次数如何增加。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码及实现 |
|---|---|
| 初始弹性 do-while 循环 | 第一栏的 Mux、Loop Body、Fork 与折返回路交代数据流方向。长回路由一个多折点的 `arrow` 绘制。 |
| Rewrite D 的适用条件再次成立 | 第一、三栏以相同浅蓝色 `PALETTE["header"]` 圈出入口处的 Supp.、Mux 与 Init. F。 |
| 多次 Rewrite A 使抑制器回到循环头 | 第三栏保留粉色控制支路，同时把紫色 Supp. 画回蓝区。标题交代本例采用的变换序列。 |
| 每次 Rewrite D 多提前执行一次循环重入 | 第二栏有一组粉色 Mux、Fork、Init. F 与虚线 True，第四栏有上下两组。支路的重复让增加量可以直接计数。 |
| 与论文前图对应 | 第一、三栏上方保留 Circuit 2a、2b 的交叉引用，栏下短句解释本次状态变化。 |

## 可迁移改造点 / Adaptation guide

- 在 `elastic_loop`、`first_rewrite_d`、`rewrite_a`、`second_rewrite_d` 中编辑各阶段节点、端口和连线。各栏在 `main` 中按阅读顺序排列。
- 用 `box` 与组内的 `label` 创建算子，用 `bubble` 标记控制端口。`arrow` 接收顺序折点，最后一点是箭头底边的中点。改变拓扑时同步调整相邻节点的连线端点。
- 用 `kind="highlight"` 标记可再次匹配的子图，用 `kind="constant"` 绘制虚线常量框。在 `PALETTE` 中统一修改颜色，在 `FONTS` 和 `LAYOUT` 中修改字号、画布、描边和箭头尺寸。

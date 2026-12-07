# 并行策略与状态复用的四格数据流图 · Parallelization and state reuse

**Source** — *DiTile-DGNN: An Efficient Accelerator for Distributed Dynamic Graph Neural Network Inference*, ISCA 2025, Figure 2.

**图注（据原文整理）** — (a)、(b) 分别展示常规时间并行和采用去冗余机制的时间并行。(c)、(d) 对应两种空间并行方案。G 的上标 α 表示快照序号，α,β 表示该快照的第 β 个分区。X 的上标 [m:n] 标出输入特征涉及的快照范围。Z 和 H 分别表示 GNN 的输出特征和 RNN 的隐藏状态，基线上的方括号标出顶点集合。

**复现结果** — 2100 × 722 px，ink IoU **0.9724**，MAE **4.36**。RGB 三通道误差均不超过 15 的像素占 **91.67%**。

## 适用原文场景 · When to use

当段落比较两种任务分配方式，并解释同一优化如何改变各自的通信时，可用列表示分配方式，用行表示优化开关。本文按快照分配时，图邻居在本地聚合，RNN 隐藏状态需要跨 tile 传递。按顶点分区时，RNN 状态可在本地传递，而 GNN 可能需要从其他 tile 取得邻居特征。

## 原文语义 → 视觉元素映射 · Text-to-visual mapping

| 原文概念 | 图中编码 | 读图示例 |
|---|---|---|
| 随时间变化的顶点和邻接关系 | 快照复用 A–G 的字母及颜色，边按快照变化 | G² 中新增的 B–C 边以红线标出 |
| 时间并行 | 左列每个 tile 接收一个完整快照，GNN 下接 RNN | (a) 中红色双向箭头位于 GNN 内，蓝色 H 箭头跨 tile |
| 时间并行中的状态复用 | (b) 保留原顶点布局，用紫色箭头标出复用的 Z 和顶点集合 | tile 1 向 tile 2 传递 A、D、E、F 的 Z¹，蓝色 H 通路仍然存在 |
| 空间并行 | 右列每个 tile 接收不同快照中同一分区的顶点，省略号压缩中间快照 | tile 1 包含 A、D。蓝色 H 留在框内，红色 X 路线跨框 |
| 空间并行中的局部复用 | 上下对齐同一条 X 路线，用上标写出实际需要通信的快照 | 看前两个 tile 之间向左传 C 的红色箭头，(c) 的 [1:4] 在 (d) 中缩为 [1] |

## 可迁移改造点 · Adaptation guide

- 在 `PANELS` 中组织比较条件。修改各 `*_tile_*` 函数里的 `node`、`edge` 和 `graph_id`，即可更换顶点、邻接关系和快照编号。
- 用 `box` 定义 tile 和计算核的边界，再用 `down` 接通核间数据流。修改 `*_communication` 中的 `arrow`、`route` 及其 X、Z、H 标签，使箭头的方向、范围与新论文的数据依赖一致。
- `PALETTE` 分别控制顶点色、核背景和通信色。`FONTS` 与 `TYPE_STYLES` 控制字形，`TEXT_RUNS` 保存重复标签的字距。`LAYOUT` 设置画布与裁切边界，移动或增加 tile 时还需调整相邻路线的端点。

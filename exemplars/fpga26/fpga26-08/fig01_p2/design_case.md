# 从代码到访存依赖图 / From code to memory-dependency graphs

**Paper** — *Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS*, FPGA ’26, Figure 1.

**Caption**

> Figure 1: Memory Dependency Graphs. (a) Code example. (b) Dependency graph after standard static analysis; each edge 𝑖→𝑗 means accesses from memory operator 𝑖 should execute in program order with those from operator 𝑗 on collision. (c) Dashed edges are automatically respected in dataflow circuits, and can thus be removed [21]. The operations corresponding to any connected component of the remaining graph can be mapped to a separate LSQ. (d) LSQ 1 is unaware of the residual edges within its induced subgraph, so it must conservatively check every access against all pending predecessor and successor instances.

**Replica validation** — 2090 × 511 px · ink_iou **0.8865** · mae **1.24**.

## 适用原文场景 / When to Use

当论文需要解释“静态分析减少了排序约束，硬件仍需检查哪些访问”时，可用同一段循环代码贯穿四个面板。例如，读者可以从 (a) 的 `load 2` 找到 (b) 中与它相连的三条出边，再观察 (c) 中哪些约束由数据流保证，以及 (d) 中队列要检查哪些方向。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | 绘图入口 |
|---|---|---|
| 循环中的读写操作 | (a) 绿色行末注释标出操作名，(b)–(d) 的椭圆复用相同名字 | `CODE`, `NODES` |
| 地址冲突时必须遵守的程序顺序 | (b) 黑色箭头从先执行的操作指向后执行的操作 | `EDGES`, `arrow()` |
| 数据流已保证的顺序 | (c) 保留节点位置，将可删除的边改为虚线，便于与 (b) 逐边对照 | `EDGES` 第三个字段 |
| 剩余依赖决定硬件分组 | (c) 青绿色边界分别围住两个队列的成员，灰色 MC 边界围住独立的 `load 1` | `LSQ1`, `LSQ2`, `MC` |
| 队列保守检查待处理的前驱和后继实例 | (d) 单独呈现 LSQ 1。两条黑箭头对应剩余依赖，四条红箭头补出队列还要检查的方向 | `DETAIL`, `EXTRA_EDGES` |

## 可迁移改造点 / Adaptation Guide

1. 在 `CODE` 中换入新例程，用行末注释给操作编号。在 `NODES` 中沿用这些名字，并给出节点中心坐标。
2. 按新例程的冲突顺序设置 `EDGES` 的起点、终点和可删除标记。根据删除虚线边后的连通分量确定分组，调整 `LSQ1`、`LSQ2`、`MC` 的 Bézier 控制点。
3. 在 `draw()` 的细节面板选取要展示的节点与剩余边，在 `EXTRA_EDGES` 中加入实现实际需要的额外检查。配套更新 `DETAIL` 和 `CAPTIONS`。
4. 用 `LAYOUT` 调整画布、代码行距和节点半径，用 `PALETTE` 与 `FONTS` 调整样式。运行 `python3 draw.py` 生成 SVG。

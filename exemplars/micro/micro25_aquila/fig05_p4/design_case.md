# 顶点分解与并行分块 · Vertex decomposition and parallel grouping

**出处**　*Rethinking Tiling and Dataflow for SpMM Acceleration: A Graph Transformation Framework*，MICRO 2025，图 5。

**原图图注**　“Figure 5: Vertex decomposition and adaptive depth traversal.”

**复刻验证**　1043 × 620 px。Ink IoU 为 **0.9401**，RGB MAE 为 **3.74 / 255**。93.81% 的像素在三个颜色通道上的绝对误差均不超过 15。

## 适用原文场景 · When to use

当段落需要解释“重新分配高阶顶点的边，怎样改变后续分块的选择”时，可用此图式。读者能从 (a) 的 A 出发，在 (b) 找到分给 A₁ 和 A₂ 的两组邻边，再到 (c) 查看遍历遇到兄弟顶点时为何回退。适合同时讨论度数上界、局部复用机会和冲突处理的算法段落。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 读者可核对的视觉证据 | Python 中的对应元素 |
|---|---|---|
| 以 T = 2 限制度数 | 对照上下两幅图，A–E、A–F 分给 A₁，A–G、A–H 分给 A₂ | `VERTICES`、`EDGES` 和面板 (a) 的阈值标签 |
| 子顶点复制父顶点的稠密行，父顶点汇总结果 | 深蓝父顶点保留原名，浅蓝子顶点沿用字母并增加下标 | `PARENTS`、`graph()`、父子顶点图例 |
| 两跳邻域提供局部复用机会 | (b) 的虚线框圈出 F–G–A₂，两支短箭头沿相邻边前进 | `LAYOUT["two_hop"]`、`ROUTES` |
| 多条遍历路径并行分组 | 红色定位符标出起点，绿、橙实线箭头及同色步骤号给出各自访问次序 | `pin()`、`ROUTES`、`LABELS["traversal"]` |
| 独占、兄弟、父子三类冲突触发回退 | 虚线箭头旁的圈号对应底表。① 指向已归入 Tile 0 的 C₁，② 对应 A₁ 与 A₂，③ 对应 C 与 C₁ | `BACKTRACKS`、`cases()`、`LABELS["conflicts"]` |
| 分块结果及工作量 | 两个虚线框各标 6 条边、5 个顶点。淡色虚线子顶点与下方的免更新说明呼应 | `VERTICES["tiles"]`、`LAYOUT["tiles"]`、`LABELS["tiles"]` |

## 可迁移改造点 · Adaptation guide

1. 更换示例图时，先改 `VERTICES` 中的顶点名与圆心，再改 `EDGES` 的两端顶点与连接方向。方向 0 位于圆的右侧，每加 1 顺时针转 45°。在不同面板沿用相同顶点名，方便追踪边的去向。
2. 调整遍历顺序时，同步修改 `ROUTES` 的起终点、弯曲量、颜色及相应步骤号。改变冲突规则时，同步更新回退箭头、圈号、表格文字和最终分块计数。
3. 调整版面时，用 `LAYOUT` 设置画布、节点半径、分块框和表格边界，用 `LABELS` 设置文字基线。用 `PALETTE` 和 `FONTS` 统一颜色和字体。运行 `python3 draw.py` 即可生成 SVG。

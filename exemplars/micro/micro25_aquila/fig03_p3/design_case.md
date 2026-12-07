# 从稀疏矩阵乘法到有向图 · Matrix-to-graph correspondence

**论文**　*Rethinking Tiling and Dataflow for SpMM Acceleration: A Graph Transformation Framework*，MICRO 2025，图 3。  
**图注**　“Figure 3: Graph interpretation of SpMM dataflows.”  
**复刻验证**　1025 × 275 px，ink_iou = 0.9989，mae = 3.78。

## 适用原文场景 · When to use

当原文提出“同一计算可以换一种表示，以显露传统遍历顺序掩盖的依赖关系”时，可选一个能逐项核对的小例子。此图先给出矩阵等式，再以相同的索引和字母画出有向图。沿每个目标节点的入边读图，就能找出更新该节点所需的源特征行。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中如何读出 | 绘图入口 |
|---|---|---|
| 稀疏矩阵 A 决定数据依赖 | 白格为零，浅蓝格为非零。列是源索引，行是目标索引 | `NONZEROS`、`matrices()` |
| 非零项对应有向边 | A[0,1] 中的 a 对应 1 → 0，A[1,0] 中的 c 对应 0 → 1。两条弯曲路径分开绘制，箭头给出各自方向 | `EDGES`、`graph()` |
| B 的每一行是源特征向量 | 橙色矩阵的行号与图的节点编号一致，节点旁的三格橙条复用矩阵的列数与颜色 | `badge()`、`grid()`、`PALETTE["feature"]` |
| C = A × B 的输出行是更新后的特征 | 节点 0 的两条入边给出 C[0,:] = a B[1,:] + b B[2,:]。更新后的图保留边与编号，特征条变为与 C 相同的深蓝色 | `feature-update` 组、`graph()`、`PALETTE["updated"]` |

## 可迁移改造点 · Adaptation guide

- 更换稀疏模式时，在 `NONZEROS` 中按（目标行，源列）录入条目，同步修改 `EDGES` 的路径、箭头和字母位置。
- 更换矩阵规模时，调整 `LAYOUT` 中三组矩阵的行列边界、`matrices()` 的索引范围，以及 `graph()` 中特征条的分格数。
- 更换图布局时，使用 `LAYOUT["nodes"]` 和 `LAYOUT["graphs"]` 确定节点位置与前后两图的间距，再移动边和特征条。使用 `PALETTE` 和 `FONTS` 统一调整配色与字体。

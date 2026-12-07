# 同一稀疏矩阵的四种视图 · Four views of sparse-matrix traversal

**论文 / Source**　*Rethinking Tiling and Dataflow for SpMM Acceleration: A Graph Transformation Framework*, MICRO 2025, Figure 8, p. 6.

**原图注 / Caption**　“Figure 8: An example of the proposed BFT format.”

**复刻精度 / Fidelity**　1039 × 510 px，`ink_iou = 0.9613`，`mae = 4.34`。逐通道误差均在 15 以内的像素占 93.23%。

## 适用原文场景 / When to Use

当论文主张「改变稀疏索引的遍历顺序，可以将分散的复用机会集中起来」时，用一个可手动核对的小矩阵贯穿全图。左上两幅建立图与矩阵的对应关系，左下展示传统行优先纤维树，右侧用三层索引展示切换遍历方向后的分组结果。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念 | 图中可核对的例子 | Python 编码 |
|---|---|---|
| 图的连接关系对应矩阵非零元 | (a) 顶点 0 和 1 双向连接，(b) 的单元格 (0,1) 和 (1,0) 均为浅蓝色 | `graph()` 的双向箭头，`MATRIX` 的非零掩码 |
| 传统纤维树按行组织，同列元素分散 | (c) 列索引 1 分别出现在行 0、2、3 下，三个虚线框和星号将它们关联 | `TRADITIONAL` 的两个 rank，`highlight()` |
| 相同列索引集中复用稠密输入 B | (d) 从列 1 沿黑箭头访问行 0、2、3，三个行节点落在同一 rank-2 虚线框内 | `BFT` 前两层，`connect()` 的第一级分支 |
| 相同行索引集中复用输出 C 的累加位置 | (d) 从行 1 沿绿箭头访问列 2、3，双虚线框圈出同一行下的两个列节点 | `BFT` 后两层，`PALETTE["pull"]` |
| Push-to-Pull 切换对应遍历维度变化 | (b) 向下扫描列后横向扫描行；(d) 的色带依次标记列、行、列，蓝色弧箭头标出切换 | `matrix()` 与 `bidirectional()` 中的方向箭头，`LABELS` |

## 可迁移改造点 / Adaptation Guide

1. **换例子。** 修改 `MATRIX`、`graph()` 的边、`TRADITIONAL` 和 `BFT` 的节点，以及两棵树的 `connect()` 边表。逐行核对传统树的叶节点，再沿 BFT 的每条路径核对列、行索引。
2. **换论点。** 选定需要跨面板追踪的同列或同行元素，将 `highlight()` 的边界、星号和引线移至对应节点，在 `LABELS` 中写明复用的操作数。
3. **换版式。** 调整 `LAYOUT` 的面板边界、网格起点、单元格边长和节点半径。层数变化时同步调整树的色带位置。字体与颜色分别由 `FONTS` 和 `PALETTE` 控制。

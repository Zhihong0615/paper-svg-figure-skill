# 从稀疏坐标追踪分块代价 / Tracing SpMM tiling costs

**原型**　三联矩阵乘法示意图。三个面板共享同一组非零坐标，通过原始行列编号追踪每种分块对输入复用和输出存储的影响。

**来源**　*Rethinking Tiling and Dataflow for SpMM Acceleration: A Graph Transformation Framework*，MICRO 2025，Figure 4。

**Original caption**　“Figure 4: The impacts of matrix tiling on SpMM: (a) row-wise, (b) column-wise, and (c) proposed non-contiguous tiling.”

**复刻指标**　2055 × 419 px，ink_iou = 0.9773，mae = 2.78。

## 适用原文场景 / When to Use

当段落将重复访存或片上存储需求归因于「哪些坐标被分到了不同块」，可以选一个编号清晰的小矩阵，画出每个分块实际涉及的 B 行和 C 行。读者可以沿着同一编号判断某行是否需要再次读取，或其部分结果是否分散在多个块中。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念 | 图中如何读出 | Python 编码 |
|---|---|---|
| 按行切 A 会重复访问 B 的行 | (a) 黑线串起不同块中同列的非零元。两个橙色 B 块都列出第 0 行，以粗框强调。 | `NEIGHBORS`、`dotted_link`、`indexed_block` |
| 按列切 A 会扩大输出存储需求 | (b) 横线串起同一行的非零元。两组蓝色 C 都保留 0–5 六行，红字标出存储代价。 | `column_wise` 的 `heavy_rows` 和行编号 |
| 高度顶点连接了两个局部子图 | (c) 顶点 4 用双色圆表示。分解后，两个子图各保留一个编号为 4 的顶点，分别承接所属边。 | `graph` 的 `nodes`、`edges`、`split` |
| 非连续编号也可组成一个 tile | 粉色块取 1、3、4、5，黄色块取 0、2、4。子图节点和对应邻接矩阵共享编号与颜色。 | `PARTITIONS`、`matrix` |
| B 复用和 C 存储取决于分块涉及的坐标 | 右端为每个 tile 画出所需 B、C 行，绿色结论对应局部复用和较小输出块。 | `non_contiguous`、`annotations` |

## 可迁移改造点 / Adaptation Guide

1. 修改 `NEIGHBORS` 定义新矩阵，再用 `PARTITIONS` 写出每个块的原始编号。同步更新各面板的 B、C 行号和坐标连线，使每条线都连接真实的非零元。
2. 更换分解案例时，在 `non_contiguous` 中更新节点位置、边及连接角度，并在 `graph` 中调整双色顶点。检查分解前后各条边的归属。
3. 用 `LAYOUT`、各矩阵的 `step` 和起点调整版面，用 `PALETTE`、`FONTS` 统一配色和字体。在 `annotations` 中将成本与收益改为新案例能够直接解释的结论。

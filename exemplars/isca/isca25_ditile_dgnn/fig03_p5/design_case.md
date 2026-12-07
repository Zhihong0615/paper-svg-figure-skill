# 四 Tile 的动态图分区与通信图 · DGNN partition and communication map

**Source** — *DiTile-DGNN: An Efficient Accelerator for Distributed Dynamic Graph Neural Network Inference*, ISCA 2025, Figure 3.

**Caption** (spacing normalized) — “An example of redundancy-free and dynamic parallelization strategy. Gᵅ˒ᵝ means β-th part of the α-th snapshot, X[m:n][V] means the input feature of vertex V in the m-th to n-th snapshots, Zᵅ[V] means the output feature of vertex V in the α-th snapshot, Hᵅ[V] means the hidden feature of vertex V in the α-th snapshot.”

**Render check** — 1043 × 620 px · ink IoU 0.9850 · MAE 2.87 (0–255 RGB).

## 适用原文场景 · When to use

当段落论证“快照与图分区放在哪个计算单元，会改变需要跨单元传送的数据”时，可用同一组顶点贯穿多个快照。读者可以沿一条边判断它连接哪两个 kernel、携带什么特征，以及是否跨越 Tile 边界。该例用上下两行区分顶点分组，用左右两列区分快照分组。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中编码 | Python 构件 |
|---|---|---|
| 快照 α 的第 β 个分区 Gᵅ˒ᵝ | 两侧虚线框展示待分配的分区；黄色箭头指向 Tile，内部小框保留相应的快照底色和分区编号 | `input-left-*`、`input-right-*`、`partition-assignment` |
| 快照与顶点的放置 | 四个实线 Tile 框中各有两个并列的快照计算单元；重复的顶点字母和颜色支持跨快照识别 | `COMPONENTS["tile-1"]` 至 `["tile-4"]`、`node()`、`edge()` |
| GNN 产生当前快照的输出特征 Z | 每个 GNN 框下方的小箭头把 Z 送至蓝底 RNN Kernel 条 | `box()`、`block()`、`output` |
| 同一快照内的空间依赖 | 红色竖向箭头跨越两行，X 标签标出需要输入的顶点 | `communication` 中的 `spatial` 箭头 |
| 连续快照的时间依赖 | 蓝色横向箭头连接 RNN，H 上标给出源快照，方括号给出顶点范围 | `arrow()`、`temporal` |
| 相似快照之间的计算复用 | 紫色横向箭头在 GNN 之间传送可复用的 Z，例如上排跨 Tile 的 Z²[B:D] | `arrow()`、`reuse` |

## 可迁移改造点 · Adaptation guide

1. 按新方案的快照并行因子和顶点并行因子调整 `COMPONENTS` 中的 Tile、快照框与两侧输入框。改变画布尺寸或统一线宽时修改 `LAYOUT`。
2. 在各分区的 `node`、`edge`、`double` 记录中更新顶点和邻接关系；同步更新源分区与 Tile 内分区的标签，保持颜色一致。
3. 按实际依赖修改 `arrow` 的起止坐标与颜色键，并更新相邻的 `text` 记录。正文、快照上标和顶点集合各有独立基线。统一配色和字体分别由 `PALETTE` 与 `FONTS` 控制。

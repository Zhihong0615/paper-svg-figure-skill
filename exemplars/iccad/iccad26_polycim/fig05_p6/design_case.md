# 迭代空间到 CIM 宏的计算映射 · Iteration-space to CIM macro mapping

**来源 / Source**　*PolyCIM: Improving Data Reuse in Digital CIM Accelerators with Polyhedral-Based Compilation*，ICCAD 2026，p. 6，Fig. 5。

**图注 / Caption**　“Figure 5: Example of computation mapping.”

**复刻指标 / Fidelity**　1027 × 783 px。Ink IoU **0.9343**，MAE **3.79**（RGB 通道范围 0–255）。

## 适用原文场景 · When to use

当论文需要解释“一个算子中的哪些迭代最终落到哪个硬件位置”时，可用同一组计算实例贯穿整幅图。本例从 Conv1D 的输入复用关系出发，先合并迭代轴，再按宏容量分块，最后把块内坐标绑定到宏行、列。读者可以沿箭头跟踪实例，也可以用相邻公式核对坐标变换。

## 原文语义 → 视觉元素映射 · Text-to-visual mapping

| 原文概念 | 视觉编码及读法 | 绘图入口 |
|---|---|---|
| 仿射调度后的语句实例 | (a) 按 jₒ 分为两组，在错位平面上用圆点标出迭代位置。图例区分实例、输入和权重。 | `lattice()`、`lattice_plane()`、`FRONT`、`BACK` |
| 合并输入复用轴 | (a) → (b) 将 i 和 jᵢ 合并为 q = 4i + jᵢ。两个四列区段接成八列，纵轴仍为 p，深度轴对应 jₒ。 | `coalesced-iteration-space` 分组、`formula()` |
| 将迭代空间分成宏大小的块 | (c) 每个平面块有 3 行、4 列。商 pₒ、qₒ 标记块所在行列，余数 pᵢ、qᵢ 标记块内位置。 | `tiled-iteration-space` 分组、`PLANE_BOUNDS` |
| 绑定到物理行列 | (c) → (d) 以 pᵢ 选宏行，以 qᵢ 选宏列。每行的输入三角形与对应实例同色，方格表示该行列位置的权重。 | `macro()`、`PALETTE` |
| 在时间与宏之间分配迭代 | (d) 四组布局分别展示一幅权重阵列和两列带时间标号的输入。两个时刻共用同一幅权重布局。 | `macro()` 中的 `row`、`col`、`slot` |

## 可迁移改造点 · Adaptation guide

- **替换算子。** 用 `FRONT`、`BACK` 的行字符串编码新实例分布。字符索引 `PALETTE`，点号对应空心虚线圆。同步更新 (b) 中的列拼接和调度公式。
- **替换宏尺寸。** 联动修改 `draw()` 中的分块切片、`macro()` 的行列范围及权重对角带规则，并将商、余数公式中的 3 和 4 换成新行列数。
- **调整排版。** `LAYOUT` 控制画布、宏组位置及权重单元间距，`PLANE_BOUNDS` 控制每个投影面的边界。公式换行或更换符号时，可用 `EQUATION_STOPS` 微调长公式的字间距。

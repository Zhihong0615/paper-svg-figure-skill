# 从迭代空间到 CIM 计算块 / Iteration space to CIM computation tiles

**论文来源 / Source**　*PolyCIM: Improving Data Reuse in Digital CIM Accelerators with Polyhedral-Based Compilation*, ICCAD 2026，§3.3.1，Fig. 4。

**原图注 / Caption**　“Figure 4: Example of the iteration space of a 1D convolution scheduled without pre-tiling.”

**复刻指标 / Fidelity**　1030 × 459 px，ink IoU **0.9712**，MAE **2.13**（RGB，0–255）。

## 适用原文场景 / When to Use

当段落需要解释“仿射调度暴露了数据复用机会，却也扩大了迭代空间的包围盒”时，可用两幅相连的图展示代价如何产生。本文的 Conv1D 从 2 × 8 × 3 扩展到 2 × 8 × 10。左图让读者看清有效点在扩展空间中的分布，右图让读者逐块辨认哪些 CIM 操作完全无效，哪些只使用了部分计算资源。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中怎样读 | 对应绘图结构 |
|---|---|---|
| 未经预分块的仿射调度 | “Affine schedule” 折箭头指向两个错位的 8 列 × 10 层点阵。前层半透明，后层仍可辨认。 | `iteration_space()`、`LAYOUT['planes']` |
| 原有迭代点与新增的无效位置 | 每列有三个相邻的实心点。它们跨列组成对角带，带外以白心圆标出。 | `active_color()`、`lattice()`、`point()` |
| 从迭代点到计算块 | “Computation Mapping” 箭头连接两图。右侧按行列排布 16 个块，每块含 4 × 3 个位置。对应点沿用左图行色，便于追踪。 | `mapped_tiles()`、`ROW_COLORS` |
| 无效计算与低利用率计算 | 红框内全是白心圆。橙框内仅有少数实心点，例如右上角橙框中仅右下位置有效。边框颜色与上方文字呼应。 | `FRAME_TYPES`、`PALETTE`、`headings` 分组 |

## 可迁移改造点 / Adaptation Guide

- **替换算例**　先在 `active_color()` 中改写有效域条件，再调整 `iteration_space()` 的行列数和 `ROW_COLORS` 的层色，使每个实心点都能对应到新算例的一次有效迭代。
- **替换硬件映射**　在 `mapped_tiles()` 中更新块尺寸、块索引与原始坐标的对应关系，同步修改 `FRAME_TYPES` 和索引标签。红、橙边框的分类应来自新算例的有效点分布和利用率判据。
- **调整版式**　用 `LAYOUT` 控制点距、半径、前后平面位置及块边界，用 `FONTS`、`PALETTE` 统一字体与配色。SVG 中每个计算块均有独立分组，可单独编辑。

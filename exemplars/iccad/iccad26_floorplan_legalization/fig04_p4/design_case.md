# 增广双二叉树与约束图叠绘 · Augmented twin trees and constraint-graph overlay

**论文来源 / Source**　*Quality-Preserving Legalization for Analytical Floorplanning*, ICCAD 2026, Fig. 4, p. 4.

**原图注 / Caption**　“Figure 4: TBMF construction for the six-block example of Fig. 3.”

**复现指标 / Fidelity**　1162 × 988 px，全图 ink_iou = 0.9755，mae = 0.56（RGB 取值范围 0–255）。

## 适用原文场景 / When to use

当段落从平面规划的树拓扑推导模块坐标时，用上排双树说明边界的来源，用下排同一个六模块平面说明边界间的距离约束。读者可以追踪一个具体实例：在左树中，A 的右虚叶为 1；在右树中，A 的左虚叶为 w。下图红边 w → 1 因而跨越 A 的宽度。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码 | 绘图入口 |
| --- | --- | --- |
| 两棵树描述同一组模块 | 并排的 τ⁺*、τ⁻* 使用相同的 A–F 黑色实线圆节点；下图六个浅灰矩形沿用这些字母 | `TREES`、`BLOCKS` |
| 每个缺失孩子补一个虚叶 | 用黑色虚线连接彩色虚线圆。τ⁺ 的左、右虚叶分别代表上、右边界；τ⁻ 的左、右虚叶分别代表左、下边界 | `draw_tree()`、`node()` |
| 边界成为约束图顶点 | 树叶与下图边界圆点共享编号和颜色。1–5 标记内部边界，w/e/s/n 标记外边界 | `BOUNDARIES`、`axis_color()` |
| 每块的宽、高分别构成有向边权 | 红色实线箭头表示 G_H 的宽度约束，蓝色虚线箭头表示 G_V 的高度约束。块名标在背景矩形中 | `ARCS`、`draw_floor()` |
| 路径权重求和得到边界坐标 | 从 w 沿红边读 w → 1 → 2 → e，依次累加 A、B、C 的宽度即可得到各边界相对 w 的横坐标 | `ARCS` 中的 w1、12、2e |

## 可迁移改造点 / Adaptation guide

1. 在 `TREES` 中按层填写节点及横坐标，给每个父节点列出有序的左右孩子。`LAYOUT` 统一控制层距、节点半径和线宽。
2. 在 `BLOCKS` 中用八列、六行的局部坐标描述矩形，在 `BOUNDARIES` 中把顶点放到对应边界上。用 `floor_origin` 和 `floor_size` 整体平移或缩放下图。
3. 按新模块的边界关系修改 `ARCS` 的起点、两个控制点和箭头端点。同步更新 `axis_color()` 的边界归属，确保同一编号在树和约束图中颜色一致。
4. `PALETTE` 和 `FONTS` 控制主图配色与字体。右缘残留正文单列于 SVG 的 `adjacent-column` 组，独立排版新图时可省略 `draw_margin()`。

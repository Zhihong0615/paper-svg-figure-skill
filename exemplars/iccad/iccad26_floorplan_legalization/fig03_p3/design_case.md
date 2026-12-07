# 从拼接平面图到双二叉树 · Mosaic floorplan to twin binary trees

**原型**　几何布局与拓扑编码并排对照。  
**出处**　*Quality-Preserving Legalization for Analytical Floorplanning*，ICCAD 2026，图 3。  
**Caption**　“Figure 3: MFTB example: (a) a mosaic floorplan with six blocks; (b) the corresponding twin binary trees (𝜏+,𝜏−).”  
**复现指标**　997 × 513 px，ink_iou = 0.9654，mae = 0.63。

## 适用原文场景 · When to Use

当段落用“选根 → 按对齐关系找邻块 → 递归至叶节点”解释布局编码时，读者需要同时看到邻块的位置和对应的父子关系。本例可从左图的 E 出发，沿上边找到左边缘对齐的 A，沿右边找到底边对齐的 F，再到右图核对 τ⁻ 的第一次分叉。后续优化固定这两棵树，因此这一静态示例也交代了优化所用的拓扑。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中如何阅读 | 对应代码 |
|---|---|---|
| Six-block mosaic floorplan | A–F 六个矩形共边铺满外框，左右两图复用相同字母标识同一块。 | `BLOCKS`、`floorplan()` |
| 同一布局的两套树关系 | 右上角实心点与实线对应 τ⁺，左下角空心点与虚线对应 τ⁻。 | `ROUTES` 的 `solid`、`dashed` |
| τ⁻ 从左下角块开始 | E 在布局左下角，在 τ⁻ 图中位于树顶。 | `BLOCKS["E"]`、`TREES["minus"]` |
| 左边缘对齐的上邻块／底边对齐的右邻块 | 从 E 到 A 的边向左下伸出，从 E 到 F 的边向右下伸出。分支方向保留子节点的左右身份。 | `TREES["minus"]` 的节点坐标与边表 |
| 无匹配邻块时递归终止 | τ⁻ 中 C、F 无子边。F 虽在第二层，也能直接读作叶节点。 | `tree()` 按边表绘制连线 |

## 可迁移改造点 · Adaptation Guide

1. 在 `LAYOUT["columns"]` 和 `LAYOUT["rows"]` 设置新布局的分界线，再用 `BLOCKS` 指定每个矩形的左、上、右、下索引。共边块应引用同一分界线。
2. 依据新布局的对齐规则更新 `TREES` 的边表和节点坐标，令左、右子节点分别落在父节点两侧。同步更新 `ROUTES`；若连接关系出现分叉，可拆成多段绘制，各段共用分叉点。
3. 在 `LAYOUT` 调整圆半径、线宽与字号，在 `PALETTE` 和 `FONTS` 调整出版样式。保留两图一致的块名，以及实心／空心、实线／虚线的配对，使黑白印刷仍能区分两棵树。

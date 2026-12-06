# 同一阵列上的布局对照 / Placement small multiples

**来源**　*AIE4ML: An End-to-End Framework for Compiling Neural Networks for the Next Generation of AMD AI Engines*, FCCM 2026, Fig. 3, p. 6.

**原图图注 / Caption**

> Fig. 3. Automatic placement based on B&B algorithm (a) compared with two greedy baselines (b,c) on a 38 × 8 AIE array (start at (0, 0), λ=1.0, µ=0.05). B&B yields shorter inter-layer connections and lower-row bias.

**复现指标**　874 × 726 px，ink_iou = 0.9304，mae = 1.61（0–255 色阶）。

## 适用原文场景 / When to Use

当段落比较多种算法如何在同一阵列上放置同一组计算图，并把层间连线长度或占用行的位置作为论据时，可用等比例面板展示布局。例如，追踪 G1 方形端点到 G2 圆形端点的箭头，就能看到 (b) 的长距离回连与 (a) 的短连接。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应代码 |
|---|---|---|
| B&B 与两种贪心基线 | 从上到下排列 (a)、(b)、(c)，共用行列尺度 | `PLACEMENTS`、`panel()` |
| 38 × 8 AIE 阵列 | 横轴为列、纵轴为行，左下角为原点，行列单位等长 | `LAYOUT`、`axes-*` 组 |
| 同一组计算图 | 同一编号的矩形在各面板中保持宽高；图内标签和端点配色帮助跨面板追踪 | `PLACEMENTS`、`PORT_COLORS` |
| 层间连接 | 黑色箭头从前一图的方形端点指向后一图的圆形端点，线长体现端点间距 | `arrow()`、`connections-*` 组 |
| 偏向低行放置 | 矩形距第 0 行的高度及其上边缘达到的行数 | `row`、`h` 与共用行刻度 |

## 可迁移改造点 / Adaptation Guide

- 替换 `PLACEMENTS` 中每个算法的布局。每项按图编号给出（左下列、左下行、宽、高），单位为阵列单元。
- 调整 `LAYOUT` 中的行列数、单元边长、面板底边及画布尺寸。若更改面板数量，在 `panel()` 中同步调整显示列刻度的面板。
- 用 `PORT_COLORS` 和 `PALETTE` 维护端点身份，用 `FONTS` 调整字体。对于含分支的计算图，将相邻编号的连线循环替换为按实际依赖边调用 `arrow()`。

# 双轴倍增的延迟热图 · Latency heatmap with doubling steps

**论文来源 / Source**　*Design Rules for Extreme-Edge Scientific Computing on AI Engines*, FPL 2026, Fig. 5, p. 6.

**原图图注 / Caption**

> Fig. 5. Latency reduction of tiling a GEMM workload / dense layer of size (8,128,128) spatially, across PK columns and PN rows of compute tiles. The API tile size (SM, SK, SN) is fixed to (4,8,8). Each arrow shows the percentage change in latency upon doubling the number of compute tiles along row/column in the AIE array.

**复现指标 / Final metrics**　975 × 788 px，ink_iou = 0.9768，mae = 2.86。

## 适用原文场景 / When to Use

适合工作负载与内核参数固定、沿两个维度分别扩展硬件资源的实验段落。读者既可找到延迟最低的配置，也可判断再增加一倍资源的收益。例如，0.282 μs 单元格上方的 12% 箭头表明，沿输出维度继续增加计算行会使延迟回升。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念 | 图形编码 | Python 实现 |
|---|---|---|
| 固定 GEMM 规模 (8,128,128) 和 API 分块 (4,8,8) | 图注交代工作负载，标题标出固定 API 参数 | `TITLE` |
| 输入与输出特征的空间分块 | 横轴向右增加计算列，纵轴向上增加计算行。刻度对同时给出分块数和每块特征数 | `TILINGS`、`axis_caption()` |
| 每种配置的实测延迟 | 单元格数字给出 μs 值，右侧色标从低延迟紫色过渡到高延迟黄色 | `LATENCY`、`PALETTE["cells"]`、`PALETTE["scale"]` |
| 仅将一个方向的计算单元数加倍 | 跨边界箭头指向新配置，白字标出相对变化，延迟上升时箭头呈暗红色 | `arrow()`、`UPWARD_LABELS` |
| 相同总并行度下的资源分配 | 沿负斜率对角线比较计算行数与列数乘积相同的配置 | 两轴均按 1、2、4、8 排列 |

## 可迁移改造点 / Adaptation Guide

- 替换 `LATENCY`（首行对应最高纵轴并行度）、`TILINGS` 与 `TITLE`。在 `axis_caption()` 中更新维度符号及特征总数。
- 新数据应按统一色标重新生成 `PALETTE["cells"]`，同步调整色条刻度范围和格内文字的明暗阈值。
- `arrow()` 按相邻值计算百分比。原图右上方标注为 12%，用显示的三位小数计算则取整为 11%，因此 `UPWARD_LABELS` 保留原图标注。迁移时清空此表或填入新实验报告值。
- 用 `LAYOUT` 调整图幅、矩阵、色条与箭头大小，用 `FONTS` 调整字号和字族。

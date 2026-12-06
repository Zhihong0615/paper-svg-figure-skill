# 共享基准的三指标折线图 · Normalized performance small multiples

**论文来源**　*NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference*，FPL 2026，图 12，第 8 页。

**原图题注**　“Fig. 12: BERT-Tiny speedup and efficiency (normalized to Azure- Lily) across sequence lengths. Left: end-to-end speedup. Middle: Area efficiency. Right: Energy efficiency.”

**复现指标**　1035 × 505 px，ink_iou = 0.9566，mae = 1.22。

## 适用原文场景 · When to Use

当实验段落比较多个硬件设计，并追问「随着输入规模增加，速度收益能否同时体现为面积和能耗收益」时，可将三项指标并排展示。本例中，序列变长时两个方案的加速比和面积效率整体上升，而能效比总体走低，仍高于基准。读者可在三个面板中选取同一序列长度，逐项比较。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 代码入口 |
|---|---|---|
| BERT-Tiny 序列长度 | 128 到 2048 的五档输入长度依次翻倍，横向等距排列 | `LENGTHS`、`LAYOUT` |
| 两种 Proposed 设计 | Proposed-1 用绿色实线和圆点，Proposed-2 用蓝色虚线和方块；三个面板共用图例 | `SERIES`、`PALETTE` |
| 以 Azure-Lily 归一化 | 橙色短虚线和菱形在各面板均位于 1 | `draw_panel()` 中的单位基准序列 |
| 端到端加速比、面积效率、能效 | 从左到右分别绘制 Speedup、Inference/s/mm²、Inference/J，各用独立纵轴 | `PANELS` 的 `label`、`ticks`、`unit` |
| 能效相对基准的倍数 | 右图的两条灰色水平虚线标出 1.4× 和 1.7×，方便读取曲线与这两个数值的关系 | `guides` |

## 可迁移改造点 · Adaptation Guide

1. 在每个输入规模下，将各方案的效率除以该规模的基准效率。由延迟换算加速比时，用基准延迟除以方案延迟。
2. 在 `LENGTHS` 替换输入档位，在 `PANELS` 替换纵轴标题及 `green`、`blue` 数值序列。每组数据与输入档位一一对应。
3. 用 `baseline` 指定单位基准到面板顶部的距离，用 `unit` 指定每个纵轴单位的图上长度。同步调整 `ticks` 和 `guides`，使标注对应新结果。
4. 在 `SERIES` 修改方案名、标记和线型。档位数量改变时，通过 `LAYOUT` 的 `x_step` 和 `width` 调整点间距和面板宽度；字号由 `FONTS` 控制。

# 双面板面积–延迟曲线 · Paired area–delay sweeps

**Paper** — *TransDot: An Area-efficient Reconfigurable Floating-Point Unit for Trans-Precision Dot-Product Accumulation with Emerging AI Formats*, FCCM 2026, Fig. 6.

**Original caption**

> Fig. 6: Area–delay trade-offs of TransDot reconfigurable datapath components. (a) Area vs. delay for a 100-bit single-mode shifter, a 100-bit multi-lane shifter with four lanes (FPnew-style: full-width + half-width + two quarter-width shifters), and the proposed 100- bit reconfigurable barrel shifter. (b) Area vs. delay comparing a multiplier with a separated dot-product datapath against the TransDot multi-mode array multiplier (pipelined vs. unpipelined).

**Replica fidelity** — 1062 × 579 px · ink_iou **0.9001** · mae **1.80**.

## 适用原文场景 · When to Use

适合比较多个硬件实现如何随延迟约束变化而改变面积的段落。每种实现需要一组配对的延迟与面积数据。例如，读者可以在左图沿 400 ps 的竖直网格线比较三种移位器，再在右图固定乘法器架构，比较加入流水线前后的曲线。两个面板各用独立量程。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中读法 | draw.py 中的编码 |
|---|---|---|
| Area–delay trade-off | 横轴为延迟（ps），纵轴为面积（μm²）。标记代表采样点，折线连接同一实现的样本。 | `Panel.x`、`Panel.y` 将 `SERIES` 中的数据映射到坐标轴。 |
| 三种 100-bit 移位器 | 左图蓝色为单模式基线，橙色为四通道基线，绿色为可重构桶形移位器。 | `SERIES["shifters"]` 的三条圆点折线 |
| 分离式乘法与点积路径、TransDot 多模式阵列 | 右图以橙色系表示分离式路径，以绿色系表示 TransDot。 | `SERIES["multipliers"]` 与 `PALETTE` |
| Pipelined vs. unpipelined | 在同一架构内，浅色三角形表示流水线版本，深色圆点表示无流水线版本。 | `marker()` 为图例与数据点绘制相同符号。 |

## 可迁移改造点 · Adaptation Guide

1. 在 `SERIES` 中替换图例、颜色键、标记及按延迟排序的 `(delay, area)` 样本。各序列可以有不同的起始延迟和样本数。
2. 在 `LAYOUT` 中分别设置量程、刻度、绘图区和图例尺寸。更换物理量时，同步更新 `axes()` 中的轴标题与单位。
3. 在 `PALETTE` 中为每类架构选色并指定流水线版本的浅色，在 `FONTS` 和各面板的 `caption` 字段中调整字体及子图说明。

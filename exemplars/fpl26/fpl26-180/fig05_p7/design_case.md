# 双参数集分面堆叠时延条形图 · Faceted latency breakdown

**来源 / Source**　*FPGA Acceleration of Fully Homomorphic Encryption with Adaptive Key Switching*，fpl26，第 7 页。  
**原图注 / Caption**　“Fig. 5. HKS and KLSS performance breakdown and comparison”  
**复现指标 / Fidelity**　1063 × 570 px，ink_iou = 0.9306，mae = 1.76（RGB 通道范围 0–255）。

## 适用原文场景 / When to Use

当论文同时讨论“哪个方法更快”和“各阶段占用多少时间”时，可把总时延和阶段耗时画在同一条上。本例的性能排序随参数集反转。Set 1 中 HKS 的时延更低（0.01 ms 对 0.03 ms），Set 2 中 KLSS 的时延更低（1.23 ms 对 1.61 ms）。两个面板采用不同刻度，使读者能看清组内差距。跨组比较应读取毫秒数值。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念或主张 | 视觉编码 | 对应代码 |
|---|---|---|
| 参数集改变问题规模 | 上下分面，行标签重复注明 Set 和 L；上图刻度间隔 0.005 ms，下图 0.25 ms | `Panel.level`、`tick_step`、`axes()` |
| HKS 与 KLSS 的相对性能 | 每个面板内两条从零起算的横条共用刻度；右端标出总时延，短条代表更快 | `PANELS`、`Row.total`、`draw_row()` |
| 四种主要原语的时延贡献 | 各段长度代表原语耗时；蓝、橙、绿、红依次对应 iNTT、NTT、BConv、KeyInnerProd | `Row.widths`、`PRIMITIVES`、`PALETTE`、`legend()` |
| 各原语占本方法总时延的比例 | 宽段内置白色百分数；窄段用黑色百分数和短引线，相邻标签上下错开 | `Row.percentages`、`Row.positions` |

## 可迁移改造点 / Adaptation Guide

1. 在 `PANELS` 中替换参数集和方法。按每个面板的量级设置 `tick_step`、`tick_spacing` 和小数位数 `precision`。
2. 有原始数据时，用「阶段时延 × tick_spacing / tick_step」计算各段 `widths`，由未舍入的时延计算百分比和总量，再分别设置显示精度。本复现保留原图量得的段宽和印出的整数百分比，显示占比之和可能为 99%。
3. 增减原语时同步更新 `PRIMITIVES`、`PALETTE` 及各行的分段数据。用 `positions` 为窄段选择 `above` 或 `below`；用 `LAYOUT` 和 `FONTS` 调整图例空间、条高与字号。

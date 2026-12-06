# 共享坐标的吞吐量对比折线图 / Small-multiple throughput curves

*Jack of All Scales: A Versatile FPGA Tensor Block for MXFP Precisions*，FPL 2026，图 6，第 8 页。

> Fig. 6: Performance results for the systolic array design targeting the baseline Agilex-5 DSP block and our proposed DSP block. E5M2 results are using the modified DSP block from design iteration 3.3 (see Table IV) to highlight its potential performance gains at a higher DSP block silicon area footprint.

复现尺寸为 1031 × 672 px。最终 ink_iou 为 **0.9705**，mae 为 **1.55**。

## 适用原文场景 / When to Use

当段落比较两种硬件设计随阵列规模变化的吞吐量，并且性能增益因数值格式而异时，可为每种格式单独绘图。统一坐标范围便于跨格式比较，各条曲线的终点也保留了两种设计覆盖的不同规模。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文语义 | 图中编码 | Python 实现 |
|---|---|---|
| 五种 MXFP 格式 | 每种格式占一个面板，以粗体标出名称 | `PANELS`、`panel()` |
| 阵列规模 N 与吞吐量 TFLOPS | 横轴为 N，纵轴为 TFLOPS；圆点标示取值，线段连接相邻点 | `px()`、`py()`、`series()` |
| 基准 Agilex-5 DSP 与提出的 DSP | 粉色与蓝绿色分别对应两种设计，右下角共用图例 | `PALETTE`、`legend()` |
| 各格式对应的性能增益 | 在格式名下标注原图报告的倍率，如 E4M3 的 10.5x | `PANELS` 中的 `gain` |
| 支持 E5M2 的较大面积变体 | E5M2 面板采用灰底及柔和配色，图注解释额外面积开销 | `panel()` 中的 `shaded` 分支 |

## 可迁移改造点 / Adaptation Guide

- 在 `PANELS` 中替换格式名、报告倍率和两组 `(N, TFLOPS)` 数据。当前点值按图像读数近似重建，新论文应使用其原始测量值。
- 用 `LAYOUT` 调整面板位置、数据单位对应的像素数和图例位置，用 `TICKS` 设置刻度。若两轴需要不同的刻度值，可在 `panel()` 中分别指定。
- 替换 `legend()` 中的设计名称、`PALETTE` 中的颜色与 `FONTS` 中的字号。仅当论文明确指出某个面板使用特殊配置时，才为该面板保留灰底。

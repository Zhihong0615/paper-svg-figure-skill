# 并列式多精度点积数据通路 · Paired multi-precision datapaths

**论文来源**　*Jack of All Scales: A Versatile FPGA Tensor Block for MXFP Precisions*，FPL 2026，图 4，第 6 页。

> Fig. 4: Left: Modified dot product unit in our proposed DSP block with fixed-point inputs (iteration 1). Right: Modified dot product unit in our DSP block with native MXFP inputs (iteration 2).

**复刻指标**　1077 × 622 px；ink_iou = 0.9724，mae = 2.34。

## 适用原文场景 · When to Use

当论文解释两代硬件如何通过共享乘法器和部分和支持多种精度时，可将两条数据通路并列，沿相同方向阅读。本例把 80 个数据输入引脚和长度为 32 的点积所带来的设计取舍落实到具体硬件。读者可以沿右图的加法链看出，MXFP6 模式如何在十个 8×8 乘法器之外调用两个 4×4 乘法器，得到 dot-12。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 可读出的视觉编码 | Python 实现 |
|---|---|---|
| 迭代一将十个乘法器中的八个扩宽至 10×10 | 左侧八个蓝色乘号对应纵向规格标签，蓝色乘积汇入同色归约块，形成 E3M2 的 dot-8 分支 | `BANKS['fixed']`、`bank()`、`REDUCTIONS` |
| 迭代二保留十个 8×8，增设两个 4×4 和四个 2×2 | 右侧红、青、紫三组乘号逐行可数；同色连线指向相应归约块 | `BANKS['native']`、`PALETTE`、`bank()` |
| 原生 MXFP 乘积需要按元素指数对齐 | “Element Exp.” 从上方接入纵向桶形移位器，乘积从左侧进入，对齐后向右输出 | `exponent-alignment` 组、`SHIFT_OUTPUT_Y` |
| 不同精度复用部分和，并选择相应点积输出 | 黑色分支和圆形加号表示继续累加的位置。沿三条线进入多路选择器，左侧可读出 dot-8/11/16，右侧为 dot-8/12/16 | `routing()`、`annotations()` |

## 可迁移改造点 · Adaptation Guide

- **改资源配置**　先在 `BANKS` 中定义各组数量与颜色，再同步调整 `LANES`、`CROSS_CENTERS`、`WIRE_Y` 和 `bank()` 中的分组边界。右侧移位器每个输出还需在 `SHIFT_OUTPUT_Y` 中有对应高度。
- **改累加与选择逻辑**　用 `REDUCTIONS` 指定各归约块的位置、长度和填色，再用 `routing()` 将真实的阶段输出接入选择器。在 `annotations()` 中更新格式、点积长度及总线位宽。
- **改版式**　`LAYOUT` 控制画布、线宽及箭头尺寸，`FONTS` 和 `PALETTE` 统一控制字体及配色。生成后可按面板、乘法器和归约块的 SVG 组单独编辑。

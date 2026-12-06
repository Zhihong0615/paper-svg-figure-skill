# 五阶段整数归一化数据通路 · Integer normalization datapath

**论文来源 / Source**　*Taming the Exponential: A Fast Softmax Surrogate for Integer-Native Edge Inference*，fpl26，Fig. 1，p. 5。

**图注 / Caption**（保留 paper_context.md 中的图注节选）

> Fig. 1. sum reduction, and reciprocal-based normalization are all expressed as integer vector operations with no floating-point or LUT-based exponential at any stage.

**复现指标 / Fidelity**　1997 × 265 px，ink_iou = 0.9136，mae = 1.19（像素值范围 0–255）。

## 适用原文场景 / When to Use

当论文逐行说明一个算子如何在硬件上执行，且读者需要追踪中间值的来源、复用和去向时，可用横向数据通路图。本例的五个阶段包含多个硬件模块。沿箭头可读出最大值与倒数分别在哪里计算、在哪里广播，以及哪些参数参与限幅和评分。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应的 SVG 组件 |
|---|---|---|
| 行最大值与广播 | 从向量操作沿箭头读到归约，再读到广播值 m | `vec-max` → `reduce-max` → `broadcast-max` |
| 无符号距离与限幅 | 截图中，上方输入线进入限幅框；下方参数存储器提供 Dmax | `distance-to-clamp`、`vec-clamp`、`parameters-to-clamp` |
| int8 MAC 仿射评分 | 框内直接写出 s = B - S*d；来自存储器的折线表示参数依赖 | `vec-mac`、`parameters-to-mac` |
| 行内求和 | 评分结果向下进入 ReduceSum，输出线通向倒数单元 | `mac-to-sum`、`reduce-sum` |
| 倒数归一化 | 菱形分出整数除法与基于移位的两种实现；两路汇入 rho 广播，再经向量乘法写入输出缓冲区 | `reciprocal-unit`、`integer-divider`、`leading-bit-detector`、`broadcast-rho`、`vec-mul`、`output-buffer` |

## 可迁移改造点 / Adaptation Guide

- 在 `BLOCKS` 中修改模块名、边界、标签中心与逐行基线。用 `dashed` 表示本图中的向量运算，用 `diamond` 引出备选实现。
- 在 `WIRES` 中按信号流向填写折点。移动模块时同步更新端点。共享参数可从同一存储框引出多条线。
- 用 `LAYOUT` 调整画布、线宽、虚线和箭头，用 `FONTS` 与 `PALETTE` 统一字体和颜色。复刻保留了目标图的顶部裁切；绘制完整新图时，相应调整 `figure-window` 并移除 `cropped-upper-edges`。

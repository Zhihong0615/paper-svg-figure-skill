# 共享 CPU 基线的双指标横条图 · Paired baseline-normalized bar charts

**论文来源**　*ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression*，FPL 2026，图 9，第 8 页。

**原图图注**　“Fig. 9: Performance comparison with Intel(R) Xeon 8470Q CPU and NVIDIA RTX PRO 6000 GPU.”

**复刻验证**　969 × 688 px，ink_iou = 0.9627，mae = 1.70。

## 适用原文场景 · When to Use

同一工作负载下，多个硬件平台在两项指标上的排名发生反转时，可将两项指标分别绘制，并固定平台行序。本文使用 CIFAR-10 上的 SpikingFormer-4-256。GPU 以批量 32 执行，延迟加速比最高；ExSpike 的能效最高。读者可以沿同一平台的行比较两幅图，再用条末数值计算平台间的比值。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| Intel Xeon 8470Q CPU 是两项指标的共同基线 | 灰色 CPU 列于首行，两图均标 1×；下图的 1 位于对数轴起点，条长为零 | `SERIES`、`PALETTE`、`project()` |
| NVIDIA GPU 与 ExSpike 在上下两图中对应相同的平台 | GPU 使用橙色下降斜线，ExSpike 使用蓝色上升斜线，共用顶部图例 | `swatch()`、`legend` 组 |
| GPU 和 ExSpike 相对 CPU 的延迟加速比分别为 318.1× 和 30.0× | (a) 从零起画在线性轴上，条长与加速比成正比 | `PANELS[0]` 的 `values` 与 `labels` |
| 两者的能效分别为 CPU 的 210× 和 7046×，ExSpike 约为 GPU 的 33.6 倍 | (b) 用十进对数轴容纳跨数量级的结果，条末直接标出原始倍数 | `PANELS[1]`、`draw_panel()` 的主次刻度 |

## 可迁移改造点 · Adaptation Guide

- **换数据**　先用同一基线将各指标换算成倍数，再按 `SERIES` 的行序填写各面板的 `values` 和 `labels`。前者决定端点，后者保留论文报告的精度。
- **换尺度**　编辑 `PANELS` 中的 `scale`、`unit` 和 `title`。线性轴的 `unit` 表示每单位的像素数，对数轴则表示每十倍的像素数。同步调整 `draw_panel()` 中的刻度范围。
- **换平台或版式**　同步更新 `SERIES`、`PALETTE`、`swatch()` 的纹理选择及图例位置。`LAYOUT` 控制画布、行距与条高，`FONTS` 控制字号。若批量大小等实验条件影响排名，可在新图注中注明。

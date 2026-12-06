# 共享 FPGA 参照的双面板对数分组柱图 / Paired log-scale latency charts

**论文来源**　GraphLeap: Decoupling Graph Construction and Convolution for Vision GNN Acceleration on FPGA，FCCM 2026，图 5。

**原图图注**　“Fig. 5: End-to-End Inference Latency (ms) for ViG and GraphLeap variants (image resolution 224 × 224) across hardware platforms.”

**复现验证**　1933 × 962 px，ink_iou = 0.9695，mae = 1.71。源代码中的延迟值根据原图柱顶位置和对数刻度反推，单位为毫秒。

## 适用原文场景 / When to Use

适用于同一模型、同一输入条件下，同时讨论算法改写与硬件部署收益的结果段落。本文报告，GraphLeap 在 CPU 和 GPU 上带来 1.03–1.23× 加速，而专用 FPGA 相对多线程 CPU 基线最高达到 95.7× 加速。读者可以在同一模型组内先比较蓝、橙两柱，观察算法改写的影响，再比较左图蓝、红两柱，读取换用 FPGA 实现后的延迟差距。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | draw.py 实现 |
|---|---|---|
| 七种 ViG 与 ViG-Py 模型，输入固定为 224 × 224 | 两面板横向排列相同的七组模型，输入尺寸由图注交代 | `MODELS` |
| CPU、GPU 分别与专用 FPGA 对比 | 左图 CPU，右图 GPU。两图重复同一组 FPGA 测量值 | `PANELS`、`FPGA` |
| 通用处理器上的算法收益 | 每组蓝柱为当前处理器基线，橙柱为该处理器上的 GraphLeap | `SERIES` 前两项、`PALETTE` |
| FPGA 上的基线与 GraphLeap | 每组绿色、红色两柱给出对应的端到端延迟 | `FPGA` 两行数据 |
| 延迟跨越数量级 | 在同一面板内，相同的垂直距离代表相同的延迟比值。左右图尺度独立，跨图读数需参照各自刻度 | `draw_panel()` 中的 `y(ms)`、`decade` |

## 可迁移改造点 / Adaptation Guide

1. 替换 `MODELS`，按同一顺序填入各平台实测的毫秒数。共用加速器的数据集中写入 `FPGA`，供两个面板引用。
2. 按新数据选择每个面板的正数上下限。设其为 L、U，则 `decade = (bottom - top) / log10(U/L)`，`intercept = bottom + decade * log10(L)`。
3. 调整 `PALETTE`、`FONTS` 和 `LAYOUT` 可修改配色、字号、面板位置与组间距。更换硬件或指标时，同步更新 `draw_panel()` 和 `legend()` 的文字，以及图注中的输入条件。

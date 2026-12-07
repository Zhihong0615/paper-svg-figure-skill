# 容量约束下的吞吐量平台期 · Capacity-limited throughput

**图式**　按上下文长度分组的双轴柱线图，以一条共享的显存容量线贯穿所有组。

**论文**　*PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference*，ASPLOS 2025，图 1。

**原图图注**　“Figure 1. Llama2-70B [12, 106] inference throughput and memory requirement on 4 A100 80GB GPUs.”

**复刻指标**　1009 × 465 px，ink_iou = 0.9573，mae = 1.43。

## 适用原文场景 · When to Use

当论文需要解释“为什么继续增大 batch 收益有限”时，可在同一工作负载下并排绘制资源需求与性能响应。本文固定模型和 GPU 配置，逐组增加上下文长度。读者可以先看蓝柱何时越过容量线，再看对应的橙线何时趋平。正文报告，吞吐量趋于饱和的 batch size 从 4K 上下文的 128 降至 32K 的 8。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | draw.py 中的实现 |
|---|---|---|
| 上下文长度从 4K 增至 32K | 从左到右四组，以竖线分隔；折线在组界断开 | `SERIES`、`LAYOUT["dividers"]`、各组 `trace-*` |
| 每种上下文下分别扫描 batch size | 每个采样位置共用一个竖排 batch 标签、一根柱和一个菱形 | `SERIES` 的各行、`batch-and-context-labels` |
| 显存需求随 batch 增长 | 蓝柱高度，读右轴 GB | `bar()`、`memory-requirement` |
| 吞吐量从快速增长转为平台 | 橙色菱形标出观测值，组内连线显示边际增益，读左轴 Tokens/s | `diamond()`、`TRACE_Y`、`throughput` |
| 4 张 80 GB A100 共提供 320 GB 显存 | 横向黑虚线与右轴 320 对齐；箭头上方分别标出设备配置及总容量 | `LAYOUT["threshold_y"]`、`memory-capacity` |

## 可迁移改造点 · Adaptation Guide

1. 替换 `SERIES` 的上下文名、batch 列表和采样位置。本复刻保存从原图量得的 SVG 坐标；用于新实验时，应先分别用右轴量程换算柱顶、用左轴量程换算菱形与 `TRACE_Y` 的纵坐标。
2. 更换硬件时，按新配置的总容量更新 `threshold_y` 和箭头文字。在 `axes()` 中同步调整单位、刻度与量程。组数或每组采样数变化时，也需调整组界与横轴标签间距。
3. 在 `PALETTE` 修改系列配色，在 `FONTS` 修改字体。原图标签的局部字距保存在 `GLYPH_ORIGINS`；新增标签默认使用字体自身的字距。

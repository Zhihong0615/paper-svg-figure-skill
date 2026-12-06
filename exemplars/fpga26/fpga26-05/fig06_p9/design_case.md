# 带容量上限的双轴批量敏感性图 / Dual-axis batch-size sensitivity plot

**Paper** — *CXL-SpecKV: A Disaggregated FPGA Speculative KV-Cache for Datacenter LLM Serving*, FPGA ’26, §4.5.3, p. 9.

**Caption** — “Figure 6: Throughput and latency vs. batch size. CXL-SpecKV enables much larger batch sizes than GPU-only baseline while maintaining acceptable latency.”

**Replica metrics** — 1017 × 631 px · ink_iou = 0.9644 · mae = 0.66（RGB 通道，0–255）。

## 适用原文场景 / When to Use

当段落讨论扩大批量能提高多少吞吐量，以及单个请求要付出多少尾延迟时，可将两项指标对齐到同一批量轴。本例从 batch 96 增至 128 时，吞吐量略降，P99 延迟仍上升。GPU-only 容量上限为读者提供了比较两种系统可运行范围的基准。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念 | 图中编码 | Python / SVG |
|---|---|---|
| Batch size sensitivity | 横轴按数值间距排列七个批量，从 8 到 128 | `SAMPLES` 第一列、`x_pos()` |
| CXL-SpecKV 的输出速率 | 金色圆点与折线，读左轴 tokens/s | `SAMPLES` 第二列、`throughput` 组 |
| Per-request latency | 珊瑚红方点与折线，读右轴 P99 毫秒值 | `SAMPLES` 第三列、`latency` 组 |
| Larger batches than GPU-only | batch 16 的竖虚线标记 GPU-only 上限；两条实测曲线延伸到 128 | `GPU_LIMIT`、`gpu-only-limit` 组 |

## 可迁移改造点 / Adaptation Guide

- 用新实验的（批量，吞吐量，P99 延迟）替换 `SAMPLES`，按批量升序排列。本复刻的数值由图中标记位置反推。
- 将 `GPU_LIMIT` 设为基线系统实测上限，并更新 `legend()` 调用中的图例名称。若要量化“可接受延迟”，需从新论文取得明确的延迟目标。
- 在 `LAYOUT` 中调整三个轴域和图例位置，在 `draw()` 中同步修改纵轴刻度。用 `TITLE` 和 `AXIS_LABELS` 更新系统名与单位；`PALETTE`、`FONTS` 和 `marker()` 控制配色、字体和点形。

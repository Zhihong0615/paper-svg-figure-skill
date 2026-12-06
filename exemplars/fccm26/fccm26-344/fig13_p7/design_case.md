# 单参数敏感性折线图 · Parameter sensitivity sweep

**来源 / Source**　*NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*，FCCM 2026，图 13。

> Fig. 13: Detailed effect of the tasks stolen across FPGAs per request. Within a wide range of values, the parameter leads to acceptable efficiencies for the scheduler.

**复现指标 / Fidelity**　796 × 502 px，ink_iou = 0.9450，mae = 0.75。代码中的效率值由原图圆点中心反推。

## 适用原文场景 / When to Use

当段落固定工作负载与硬件配置，讨论一个可调参数在多档取值下如何影响效率时，可用此图同时呈现峰值和峰值两侧的变化。本文固定 Benchmark 1、8 片 FPGA、任务延迟 16，在对负载均衡敏感的配置下改变每次请求窃取的任务数。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | 代码位置 |
|---|---|---|
| 每次请求窃取的任务数从 16 倍增到 1024 | 横轴按 log₂ 定位，每次翻倍占相同距离，刻度保留实际任务数 | `SAMPLES`、`x_position()` |
| 固定配置下的调度效率 | 每个蓝色圆点代表一个实测档位，纵轴以百分比读数，水平虚线间隔 10 个百分点 | `y_position()`、`draw_axes()`、`marker()` |
| 128 个任务附近效率最高，继续增大参数会引发任务往返迁移 | 折线在 128 处达到约 76%，随后下降至 512 处约 64%，在 1024 处回升至约 71%。迁移机制由正文解释 | `draw_series()` |
| 较宽参数范围内仍有可接受的效率 | 对照同一纵轴可读出 64 至 1024 的各采样点均在约 64%–76% 之间 | `SAMPLES`、`draw_legend()` |

## 可迁移改造点 / Adaptation Guide

- 将新实验的参数和实测效率按参数升序填入 `SAMPLES`，替换 `X_LABEL`、`Y_LABEL` 和 `SERIES_LABEL`。将固定实验条件写入图注。
- 对倍增扫描保留 `x_position()` 的对数映射。若问题关心参数的绝对增量，可改用线性映射。用 `LAYOUT` 的 `y_min`、`y_max`、`y_step` 指定显示范围与刻度。
- 用 `LAYOUT` 设置画布、绘图区、线宽和点半径，在 `draw_axes()`、`draw_legend()` 中调整标签和图例位置。`PALETTE` 和 `FONTS` 控制配色与排印。

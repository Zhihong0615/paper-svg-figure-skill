# 逐 token 延迟分解 · Stacked latency breakdown

**论文来源**　*CXL-SpecKV: A Disaggregated FPGA Speculative KV-Cache for Datacenter LLM Serving*，FPGA ’26，图 3，§4.3.3。

**原图图注**

> Figure 3: Per-token latency breakdown showing compute vs. memory access time. CXL-SpecKV successfully hides most disaggregation latency through prefetching.

**复现指标**　1018 × 636 px，ink_iou = 0.9893，mae = 0.64。

## 适用原文场景 · When to Use

当段落既比较多个系统完成同一单位工作的总耗时，又解释优化影响了哪一段耗时时，可使用同尺度堆叠柱。本例以生成一个 token 为单位。读者先比较 CXL-NoSpec 与 CXL-SpecKV 的总延迟（23.5 ms 与 20.1 ms），再比较两根柱顶的红色段，即可看出预取主要缩短了显露在生成路径上的访存时间。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | draw.py 实现 |
|---|---|---|
| 不同系统 | 横轴依次排列 GPU-Only、CXL-NoSpec、CXL-SpecKV，以 GPU-Only 提供基线 | `SYSTEMS` 的顺序和名称 |
| Per-token generation latency | 从零起算的柱高表示每个 token 的总耗时，柱顶标出毫秒数 | `AXIS_LABEL`、`TICKS`、`SYSTEMS` 中的总量标签 |
| Compute time | 浅蓝底段共用零基线，可直接比较高度 | `SERIES` 的 compute 项与 `PALETTE["compute"]` |
| Memory access time 与预取效果 | 红色顶段的厚度表示访存耗时，启用预取后明显变薄 | 各系统的 memory 时长与 `PALETTE["memory"]` |

## 可迁移改造点 · Adaptation Guide

- 在 `SYSTEMS` 中替换系统名、两段耗时与总量标签。本复本的分段值按像素高度估算，总量标签按原图抄录。用于新论文时，从实测分量计算总量，最后统一舍入。
- 用 `TITLE`、`AXIS_LABEL` 和 `SERIES` 更新指标、单位与图例。两段须按同一工作单位计时，且可以相加。
- 用 `LAYOUT` 的 `pixels_per_ms` 和 `TICKS` 共同调整量程，为最高柱的标注留出空间。`bar_fraction` 控制柱宽，`PALETTE` 和 `FONTS` 控制颜色与字体。

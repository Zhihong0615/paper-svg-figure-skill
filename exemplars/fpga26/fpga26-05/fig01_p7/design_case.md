# 跨模型吞吐量分组柱状图 · Grouped throughput comparison

**论文来源 / Source**　*CXL-SpecKV: A Disaggregated FPGA Speculative KV-Cache for Datacenter LLM Serving*, FPGA ’26, Figure 1, p. 7.

**图注 / Caption**（合并原文断行）

> Figure 1: Throughput comparison across different models and workloads. CXL-SpecKV achieves 2.1-3.2× higher throughput than GPU-only baseline by enabling larger batch sizes.

**复现指标 / Fidelity**　1030 × 459 px，ink_iou = 0.9668，mae = 1.10。

## 适用原文场景 / When to Use

当实验段落声称一种系统在多个模型和参数规模下都能提高端到端吞吐量时，用同组柱高回答“每秒多处理多少 token”，用柱顶倍率回答“相对 GPU 基线提升多少”。本面板固定 Chatbot 工作负载。图注将收益归因于更大的批量，图中直接测量的指标是吞吐量。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| 跨模型、跨参数规模比较 | 八个等距簇，各用两行标明模型与规模 | `MODELS`、`LAYOUT` |
| End-to-end throughput | 共享零基线和线性纵轴，单位 tokens/s | `y_position`、`bar` |
| 与三种基线比较 | 每簇从左到右为 GPU-Only（蓝）、CPU Offload（红）、CXL-NoSpec（绿）、CXL-SpecKV（金） | `SERIES`、`PALETTE` |
| 各模型相对 GPU 的收益 | 金柱上方用深棕色标记倍率 | `MODELS` 每行末项、`annotation` 色值 |
| 跨模型平均收益 | 标题下的浅米色框并列给出相对 GPU 和 CPU 的 2.4× 与 4.3× | `SUMMARY` |

## 可迁移改造点 / Adaptation Guide

- 替换 `MODELS` 中的模型、规模、吞吐量和倍率。此复现的柱高由像素换算，倍率按图面转录。图注下界为 2.1×，Gemma 7B 柱顶写作 2.0×。
- 在 `SERIES` 中设置方案顺序和图例名称，用 `PALETTE` 设置对应的填充与描边。换用新实验数据时，按论文的基线和平均方法更新 `SUMMARY`。
- 在 `LAYOUT` 中联合调整每千单位的像素高度、刻度上限和间隔。模型数量变化时调整簇间距与柱宽，并在 `TITLE` 中注明工作负载。`FONTS` 控制各级文字字号。

# 分配置能效与跨配置几何平均｜Grouped efficiency bars with a geomean panel

**出处 / Source**　*LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs*, FCCM 2026, p. 9, Fig. 12.

**原图注 / Caption**　“Fig. 12. Energy efficiency (tokens per Joule) of LUT-LLM and GPUs with BF16, INT8, and INT4 precision.”

**复刻指标 / Fidelity**　1065 × 371 px · ink_iou **0.9270** · mae **2.29**。柱高由原图量读，保留图中的系列顺序和两套纵轴刻度。

## 适用原文场景 / When to Use

当段落同时讨论“同一工作负载下哪种实现更省电”和“这种优势能否跨配置保持”时，可将逐项比较和总体比较并列。本文还讨论输出长度对能效差距的影响，因此主图先固定输入长度，再将输出长度从 16 增至 64、256，便于沿横轴追踪同一颜色的柱顶。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念或论断 | 视觉编码 | Python 入口 |
|---|---|---|
| 每焦耳生成的 token 数 | 左图共用零基线，柱高直接表示 tokens/J | `CONFIGS`, `LAYOUT["config"]` |
| A100、MI210 及其不同量化精度 | 每簇固定顺序比较五种 GPU 配置，图例列出硬件和精度 | `SERIES`, `PALETTE`, `legend()` |
| 输出变长时 LUT-LLM 与 GPU 的差距扩大 | 每簇最右的黄绿色柱代表 LUT-LLM；在相同输入长度下，读者可横向比较它与其他柱的高度差 | `CONFIGS`, `bars()` |
| 跨配置的总体能效优势 | 右侧窄面板用相同颜色与顺序展示六个几何平均汇总值，纵轴沿用原图的归一化能效标签 | `GEOMEAN`, `LAYOUT["summary"]` |

## 可迁移改造点 / Adaptation Guide

1. 用新实验的输入/输出长度对和绝对能效替换 `CONFIGS`，按 `SERIES` 顺序填写每行数值。在 `GEOMEAN` 中填入按新论文归一化口径计算的汇总量。
2. 增减平台或精度时，同步调整 `SERIES`、`PALETTE`、每行数据和图例列位置 `legend_columns`，让两个面板继续共享同一系列顺序。
3. 在 `LAYOUT` 中调节面板边界、每单位像素数、柱宽和簇间距。更换指标时，在 `main()` 中更新轴名与刻度数，并用 `FONTS` 调整字号。

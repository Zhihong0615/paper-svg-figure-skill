# 分配置加速比与几何平均值 · Grouped speedups with geometric means

**论文来源**　*LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs*，FCCM 2026，第 8 页，图 11。[论文上下文](paper_context.md)

**原图图注**　“Fig. 11. End-to-end and decode speedup of LUT-LLM and GPUs (both in 7nm process node) with BF16, INT8, and INT4 precisions.”

**复刻指标**　1061 × 566 px，ink_iou = 0.9513，mae = 3.31。柱值按原图刻度和柱高估读。[完整指标](metrics.json)

## 适用原文场景 · When to Use

当一段评测既报告特定推理阶段的收益，又用跨配置平均值概括系统表现时，可使用此图式。例如，论文报告 LUT-LLM 相对 A100 INT4 的解码加速比为 1.10×。读者可以先在右下角比较两根汇总柱，再沿同一行查看六种序列长度配置下的差距。上排则显示解码收益在端到端推理中保留了多少。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应代码 |
|---|---|---|
| 输入长度 32、128 与输出长度 16、64、256 的组合 | 左侧每行六簇，按相同顺序对齐，共用底部的长度对标签 | `CONFIGS`、`LAYOUT["group_step"]` |
| GPU 型号与精度、LUT-LLM | 每簇六柱。蓝、青、橙表示 A100 的三种精度，红、绿表示 MI210 的两种精度，黄绿色表示 LUT-LLM | `SERIES`、`PALETTE`、`draw_legend` |
| 端到端与解码加速比 | 上排展示端到端，下排展示解码。各面板从零起绘，A100 BF16 的蓝柱固定为 1× | `END_TO_END`、`DECODING`、`draw_panel` |
| 跨配置的几何平均及方法间比值 | 右侧独立面板沿用每行的颜色与顺序。右下图的黄绿色柱约 2.86×，橙柱约 2.62×，两者之比约为 1.10 | `PANELS["end-to-end-mean"]`、`PANELS["decoding-mean"]` |

## 可迁移改造点 · Adaptation Guide

1. 在 `CONFIGS` 中定义新配置，在 `SERIES` 中定义方法顺序。两张数据表按配置逐行填写，每行的数值顺序对应图例顺序。
2. 用新实验的统一基准计算加速比，再按方法取跨配置的几何平均值，将结果填入两个均值面板。每个面板可通过 `PANELS` 独立调整边界、单位高度和刻度。
3. 调整 `LAYOUT` 的柱宽、簇间距与图例列位置，为最长标签留出空间。通过 `PALETTE` 和 `FONTS` 统一颜色及字号，再运行 `python3 draw.py`。

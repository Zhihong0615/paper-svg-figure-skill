# 双指标嵌套分组柱状图 · Grouped bars for a two-factor design sweep

**来源 / Source**　*ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA*, FCCM 2026, Fig. 8.

**图注 / Caption**　“Figure 8: Design space exploration of weight bit-widths W and quantization block sizes B.”

**复现指标 / Fidelity**　994 × 628 px · `ink_iou` 0.9434 · `mae` 3.70.

## 适用原文场景 / When to Use

当论文用离散参数扫描解释配置选择时，可将一个参数作为分区，另一个参数作为区内横轴，并用同一组颜色追踪不同模型。此例需要读者同时看出 3-bit 的精度损失、5-bit 的边际收益，以及小模型对块大小的敏感性。

Use this pattern when a claim depends on comparing the same settings across model sizes and metrics. Here the authors use the sweep to justify 4-bit weights and a block size of 32.

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文语义 / Claim or variable | 视觉编码 / Encoding in draw.py |
|---|---|
| 量化块大小 B 决定粒度 | `BLOCKS` 从左至右排列 16、32、64。虚线划分区间，加粗标题标明 B。 |
| 权重位宽 W 存在收益拐点 | 每区按 `WEIGHTS` 重复 3、4、5。B = 32 时，ViM-t 的 Top-1 从 62.9% 升至 74.2%，再升至 75.3%。 |
| 小模型对粗粒度更敏感 | `MODELS` 与 `PALETTE` 固定三根柱的顺序与颜色。沿各区的 W = 3 浅蓝柱比较，ViM-t 的 Top-1 依次为 67.3%、62.9%、54.9%。 |
| Top-1 和 Top-5 描述同一组实验 | `PANELS` 上下对齐九组配置，纵轴分别为 50–90% 和 70–100%。旋转标签保留原图精度，最短柱的数值置于柱外。 |

## 可迁移改造点 / Adaptation Guide

- **替换实验数据。** Change `BLOCKS`, `WEIGHTS`, and `MODELS`. In each panel’s `data`, supply one row per (block, weight) pair, with one percentage string per model in legend order.
- **选择比较尺度。** Set each panel’s `title`, `low`, and `high` for the new metric. Read heights against that panel’s scale.
- **调整版式。** Edit `LAYOUT` for canvas size, plot width, and bar width. Clear `cluster_offsets` for uniform spacing. Adjust panel baselines and legend positions when the number of categories changes.
- **设置样式。** Set model colors in `PALETTE` and label styles in `FONTS`. Run `python3 draw.py` to regenerate the SVG.

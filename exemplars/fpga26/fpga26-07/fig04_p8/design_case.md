# 精度分层的成对位宽分布图 · Paired bit-width distributions by accuracy

**论文来源 / Source**　*HGQ: High Granularity Quantization for Real-time Neural Networks on FPGAs*，FPGA ’26，Figure 4。

**原图注 / Caption**　“Figure 4: Distributions of the weights and data activations bit-widths of the HGQ models for HLF JSC task (CERNBox).”

**复现指标 / Fidelity**　987 × 517 px，ink_iou = 0.9320，mae = 2.67（0–255 灰度尺度）。

## 适用原文场景 · When to Use

当论文需要说明混合精度模型如何分配位宽，以及这种分配如何随模型准确率变化时，可使用成对小图。同一行横读权重与激活的差异，同一列纵读不同模型的差异。本例中，权重集中在 0 bit，激活则分布于多个位宽。沿准确率降低的方向阅读，高位宽端的可见分布逐渐缩短。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 实现位置 |
|---|---|---|
| HLF JSC 的三个代表性 HGQ 模型 | 每个模型占一行，右侧标出 75.3%、74.5%、72.4% 的准确率 | `MODELS`、`make_figure()` |
| 权重与激活具有异构位宽 | 左列为权重，右列为激活，每根斜线柱对应一个整数位宽 | `COLUMNS`、`draw_bar()` |
| 多数权重被剪枝 | 左列保留 0 bit 档，其柱高可与同一模型的正位宽档直接比较 | 权重序列下标 0 |
| 少数参数仍使用较高位宽 | 对数纵轴同时呈现主体和稀有档位，相邻标注相差两个数量级 | `axes()`、`MODELS` 中的柱顶位置 |
| 用模型性能换取较低资源消耗时，位宽总体减小 | 各行共用列内横轴范围，便于追踪高位宽尾部；右侧数字标记模型性能 | `Column.bin_pitch`、`LAYOUT`、行准确率 |

## 可迁移改造点 · Adaptation Guide

- **替换数据。** 在 `MODELS` 中更新准确率及两组按位宽递增排列的序列。当前序列记录从原图量得的柱顶距面板上沿的像素距离。迁移到实测比例时，可将正占比 `p` 转换为 `H × log10(p_max / p) / log10(p_max / p_min)`，其中 `H` 是面板高度，并按同一尺度更新 `axes()` 的刻度。用 `None` 表示无可见柱的档位。
- **更换比较对象。** 在 `COLUMNS` 中修改列名、零位宽位置、档距与主刻度间隔。同一列内保持各行尺度一致，使尾部长度可比较。
- **调整版面。** 在 `LAYOUT` 中调整行距、面板尺寸、画布及标签位置，在 `FONTS` 与 `PALETTE` 中统一字体和颜色。SVG 按模型、面板、位宽档分组，可逐柱编辑。

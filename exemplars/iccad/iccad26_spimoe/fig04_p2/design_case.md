# 受控路由下的分组延迟柱图 · Paired latency bars

**Paper** — *SPIMOE: Exploiting Hybrid Sparsity for Reasoning MoE Inference on Heterogeneous PIM Architectures*, ICCAD 2026, Figure 4.

**Caption** — “MoE FFN execution time comparison under enforced identical routing decisions across tokens.”

**Replica** — 844 × 385 px · ink_iou **0.9241** · mae **1.86**. 柱高由原图坐标反算，数值单位为 ms。

## 适用原文场景 · When to Use

当段落要解释稀疏专家激活如何产生小批量、窄矩阵的 FFN 工作负载，并比较两种硬件在该条件下的表现时，可将相同批量的两根柱并排。图中 batch size 为 2 时，PIM 延迟约为 0.65 ms，A100 GPU 约为 9.7 ms。批量达到 64 时，两者分别约为 20.7 和 22.1 ms。读者可以直接看到小批量下的延迟优势，也可以判断它在较大批量下还有多少。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 两个平台在相同路由条件下执行 MoE FFN | 每组两柱共享横轴位置和零基线，路由条件由图注说明 | `SERIES`、`draw_plot()` |
| 批量从 2 倍增至 64 | 六个等距类别，每组下方标注实际批量 | `BATCH_SIZES` |
| A100 GPU 与 PIM | 左柱青绿色斜纹，右柱橙色横纹，顶部图例复用同一纹理 | `SERIES`、`PALETTE`、`create_hatches()` |
| FFN 执行时间 | 柱高按毫秒线性映射，纵轴每 5 ms 一格；同组柱顶的垂直距离就是延迟差 | `SERIES[*]["values"]`、`LAYOUT` |

## 可迁移改造点 · Adaptation Guide

- **替换实验数据**：在 `BATCH_SIZES` 中填入新批量，在两个 `SERIES` 条目的 `values` 中按同一顺序填入对应延迟。按新数据范围设置 `LAYOUT["max_ms"]` 和 `LAYOUT["tick_step"]`。
- **替换比较对象**：修改 `SERIES` 的 `name`，以 `swatch` 和 `label_x` 调整图例间距。保留不同纹理，便于灰度打印时识别硬件。
- **调整版面**：用 `LAYOUT` 控制画布、绘图区、柱宽和组内间距，用 `FONTS` 调整字体。更换指标时，同步更新 `draw_plot()` 中的轴名和单位，并在图注中写明受控条件。

# 双模型注意力概率曲线矩阵 · Paired attention profiles

**论文来源 / Source**　*Taming the Exponential: A Fast Softmax Surrogate for Integer-Native Edge Inference*，FPL 2026，第 7 页，图 2。

**原图注 / Caption**

> Fig. 2. Attention probability curves for broad and focused heads from BERT-Tiny (top) and selected BERT-Small heads (bottom), comparing float32 softmax and retrained HCCS. Differences in absolute probabilities are expected, especially on focused heads: HCCS is a surrogate rather than an exact softmax replica, and retraining adapts the model to a new but effective attention distribution.

**复刻指标 / Fidelity**　2043 × 648 px，ink_iou = 0.9443，mae = 0.85（0–255 色阶）。

## 适用原文场景 / When to Use

当论文讨论「在同一输入上，更换归一化方法并重新训练后，注意力分配发生了什么变化」时，可以为每个注意力头叠画两条概率曲线。读者可直接沿横轴检查主峰是否落在同一个 key，以及其余位置的概率如何变化。每个面板有独立的纵轴范围，跨头比较绝对概率时需读取刻度。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应实现 |
|---|---|---|
| SST-2 样本中的 64 个 key | 按原顺序连接索引 0–63 的概率值，所有面板横轴对齐 | 两个序列的元素下标，`LAYOUT["key_ticks"]` |
| float32 softmax 与重训练 HCCS | 黑色实线为基线，蓝色虚线为 HCCS；同一面板共用概率标尺 | `Panel.baseline`、`Panel.hccs`、`panel_plot` |
| BERT-Tiny 与 BERT-Small | 上、下两行分别展示两个模型，每格对应一个层与头的组合 | `PANELS` 按行排列，`Panel.head` 标识层和头 |
| 以跨样本平均注意力熵选取 broad 与 focused heads | 选头依据决定展示哪些面板；曲线展示所选样本的逐 key 概率 | `Panel.ticks` 和 `Panel.limits` 定义概率轴 |
| 代理模型重新分配概率质量 | 两条曲线在同一 key 处的纵向间距显示绝对概率差 | 两个序列使用同一个 `y(probability)` 映射 |

## 可迁移改造点 / Adaptation Guide

1. 在 `PANELS` 中替换头名称与两条等长概率序列，按新数据设置 `limits`、`ticks`。序列长度决定横向采样间距，`key_ticks` 控制显示哪些索引。
2. 用 `LAYOUT` 调整面板宽高、列间距和每行顶部位置。当前参考裁图截去了上排标题与上边框；展示完整标题时，应预留上边距、调整 `crop_top`，并在 `panel_plot` 中启用上排标题。
3. 用 `PALETTE`、`FONTS` 和 `stroke_dasharray` 调整颜色、字体与虚线节奏。运行 `python3 draw.py` 即可重新生成 SVG。

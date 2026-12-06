# 按模型分行的位宽分布图 · Bit-width distributions by model

**出处 / Source**　*HGQ: High Granularity Quantization for Real-time Neural Networks on FPGAs*，FPGA ’26，图 5。

**原图注 / Caption**　“Figure 5: Distributions of the weights and data activations bit-widths of the HGQ models for the muon tracking task.”

**复现指标 / Fidelity**　1004 × 547 px，ink_iou = 0.9431，mae = 2.45（0–255 灰阶）。

## 适用原文场景 / When to Use

适合说明模型性能与资源消耗之间的取舍如何改变离散参数的分布。本文的 μ 子径迹重建模型采用异构位宽。沿左列从上往下读，角分辨率从 1.90 mrad 变为 2.38 mrad，零位权重占比上升，高位宽尾部缩短。沿同一行横向读，可以观察同一个模型的激活值是否也集中在相同位宽。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应源码 |
|---|---|---|
| 三个代表性 HGQ 模型 | 每行一个模型，右侧用角分辨率及单位标识 | `MODELS`，`shared-labels` |
| 权重与数据激活的异构位宽 | 左列为权重，右列为激活。横轴每个整数对应一个位宽 | `COLUMNS`，`panel()` |
| 量化至零位即剪枝 | 左列保留 0 位柱，可沿列比较剪枝比例 | `MODELS` 中各权重序列的第 0 项 |
| 常见位宽与稀有高位宽并存 | 柱顶表示该位宽的占比。六幅图共用从 1 到 10⁻⁴ 的对数纵轴，以便比较长尾 | `bars()`，`LAYOUT["floor"]` |
| 比较同一统计量 | 各面板采用相同的黑色斜线填充，变量与模型由行列位置识别 | `PALETTE`，`hatch_pitch`，`hatch_width` |

## 可迁移改造点 / Adaptation Guide

- **替换数据**　在 `MODELS` 填入模型标识及两组占比。序列下标就是整数位宽，空档填 0。复现中的占比由发表图的柱高反算，新论文可直接填入按对象分别归一化的实测频数。
- **调整坐标**　在 `COLUMNS` 修改列标题、零位中心、柱间距和主刻度间隔。改变数量级范围时，同步更新 `LAYOUT["floor"]` 与 `panel()` 中的指数标签。
- **调整版式**　在 `LAYOUT` 修改面板宽高、行距和画布，并在 `draw()` 调整右侧指标的标题、单位和基线。独立出图时可移除 `cropped-caption-fragments`，该组仅复现原截图上缘残留的图注笔画。

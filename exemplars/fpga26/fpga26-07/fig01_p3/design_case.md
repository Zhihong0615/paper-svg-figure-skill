# 逐参数量化前后对照 · Per-parameter quantization

**Paper source** — *HGQ: High Granularity Quantization for Real-time Neural Networks on FPGAs*, FPGA ’26, Figure 1.

**Original caption** — “An illustration of the HGQ quantization scheme on weights and activations. In this example, each weight and activation has its own learnable bit-width. Parameters with zero bit-width are effectively pruned.”

**Replica fidelity** — 842 × 263 px · ink_iou 0.9799 · mae 0.69.

## 适用原文场景 · When to Use

当方法段落说明训练如何为每个权重和激活分别学习位宽，并使零位宽参数被剪枝时，可用这组并排网络图。左右保持层序和节点位置，读者可以追踪同一个激活，观察它的位宽和相邻权重如何变化。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 控制项 |
|---|---|---|
| 量化前的参考网络 | 左侧四层网络，相邻层全连接，边和圆环各用统一线宽 | `LAYOUT["rows"]`、`edge_width`、`dense_ring` |
| HGQ 量化过程 | 灰色水平箭头从原网络指向量化后的网络，下方标记方法名 | `transformation()`、`LAYOUT["label"]` |
| 每个权重有独立的可学习位宽 | 右图每条保留的边按相对位宽改变粗细 | `CONNECTIONS`、`edge_unit` |
| 每个激活有独立的可学习位宽 | 同一层内的空心节点使用不同环宽 | `RING_CLASSES` |
| 零位宽等效于剪枝 | 右图第二层中间位置留空；两个保留节点之间也可省略连线 | `SURVIVORS` 保留节点索引，`CONNECTIONS` 中的 0 跳过该边 |

## 可迁移改造点 · Adaptation Guide

1. 在 `LAYOUT` 中调整两组横坐标和分层纵坐标。左右图沿用相同的层序和节点索引，以便逐项对照。
2. 在 `SURVIVORS` 中列出每层保留的原节点索引，再按保留顺序设置 `RING_CLASSES` 和 `CONNECTIONS`。每个连接矩阵的行对应来源节点，列对应下一层的目标节点。
3. 原图中的粗细表达相对位宽。迁移到具体数值实验时，可将测得的位宽映射到环宽和边宽，并添加数值图例。替换方法时同步更新 `LAYOUT["label"]` 和 SVG 标题。

# 共享零点的横向堆叠延迟图 · Horizontal stacked latency breakdown

**来源 / Source**　*ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA*, FCCM 2026，图 5，第 4 页。

**原图注 / Caption**　“Figure 5: Latency breakdown of quantized versus FP16 linear layers (In=384, Out=768) on an NVIDIA RTX 3090.”

**复刻验证 / Fidelity**　660 × 272 px，ink_iou = 0.8963，mae = 3.68。

## 适用原文场景 · When to Use

当论文需要解释某一实现为何更慢，且可以把同一算子的总延迟分解为可相加的阶段时，可使用此图。本文在 RTX 3090 上比较相同输入、输出维度的线性层。读者先从条末读出量化路径的 0.230 ms 和 FP16 的 0.063 ms，再从色段看出动态激活量化阶段的耗时已超过整个 FP16 基线。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 参数 |
|---|---|---|
| 相同层尺寸下的两种实现 | Quantized 和 FP16 两行从同一零点起画，条长按毫秒线性缩放 | `ROWS`、`LAYOUT["plot"]`、`LAYOUT["axis_max"]` |
| 动态量化须计算激活统计量 | 量化行起始的浅蓝灰色长段表示动态激活量化阶段 | `activation` |
| 两种实现均执行矩阵乘法 | 青色段在两行中均表示 MatMul，可直接比较段宽 | `matmul` |
| 量化路径还有反量化开销 | 量化行末尾接深蓝色段 | `dequant` |
| 端到端延迟差异 | 条末斜体数字为各阶段时长之和，保留三位小数 | `chart()` 中的 `total` |

## 可迁移改造点 · Adaptation Guide

- 在 `ROWS` 中替换实现名、按执行顺序排列的阶段时长、行中心和数值标签位置。本复刻按原图段宽估算阶段时长，原图直接标注的数值只有两行总量。用于新实验时应填入实测分项值。
- 若阶段集合改变，在 `PALETTE` 中定义颜色，在 `LEGEND` 中同步更新色块、名称与位置。同一阶段在各行使用同一个颜色键。
- 在 `LAYOUT` 中调整轴上限、刻度步长、单位标题、画布和边框尺寸。行数增加时扩展绘图区高度，并为各行设置中心位置。

# 分块加速与整网事件缩减 · Block-wise speedup and total event reduction

**原型**　四列双行柱状图。每列对应一个模型，上排比较计算块，下排比较整网，嵌入小图使用独立纵轴。

**论文来源**　*ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression*，FPL 2026，Fig. 7。

> Fig. 7: Performance analysis under different APEC group sizes. (a)–(d) show the block-wise throughput speedup over the baseline without APEC for VGG11, ResNet18, SpikingFormer-4-256, and SpikingFormer-2-512, respectively. VGG11 is divided into five convolutional blocks (Conv𝑥), ResNet18 is divided by residual blocks (Res𝑥), SpikingFormer-4-256 is divided into the spiking patch splitting (SPS) stage and encoder blocks (Enc𝑥), and SpikingFormer-2-512 is partitioned more finely into SPS, spike-driven self-attention (SSA), and feedforward network (FFN) components. (e)–(h) show the corresponding total event reduction compared with the baseline without APEC.

**复现指标**　2175 × 774 px，ink_iou = 0.9526，mae = 2.79（0–255 通道尺度）。

## 适用原文场景 · When to Use

当段落既要说明一个架构参数对各计算阶段的影响，又要报告整网收益时，可采用这种布局。读者先在同一计算块内比较 G2、G4、G8 的吞吐，再沿同列向下查看各配置对应的整网事件缩减比。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 论文概念 | 图形编码 | Python 入口 |
|---|---|---|
| 四组模型与数据集 | 每列一个模型，标题标明数据集 | `MODELS`、`panel()` |
| 模型内部的计算划分 | 上排横轴沿计算顺序展开，从 VGG 卷积块到 SpikingFormer 的 SPS、SSA、FFN | `MODELS` 中的区块名 |
| APEC 分组大小 | 蓝色正斜线、橙色反斜线、青色交叉线分别标识 G2、G4、G8 | `PALETTE`、`SERIES`、`bar()` |
| 相对无 APEC 基线的吞吐 | 每块三根并列柱，1.0 虚线标出基线 | `throughput`、`ordinate()` |
| 附图中的 O<sub>G</sub> 指标 | 小框内以 B、2、4、8 对照，按模型设置纵轴刻度 | `INSETS`、`inset()` |
| 整网事件缩减比 | 下排灰色 Baseline 柱标明 1.0，后三柱与上排配置逐一对应 | `events`、`SERIES` |

## 可迁移改造点 · Adaptation Guide

- 在 `MODELS` 中替换标题、计算块名称、每块的三组吞吐比和整网的四个事件缩减比。本副本按图中柱高取值。例如，VGG11 的 G2 事件缩减比在图中约为 1.34，引用段落写作 1.62。
- 修改 `LAYOUT` 的列起点、柱宽和组间距以容纳新的模型和分块数。在 `panel()` 中同步设置每行的基准、比例尺和刻度。
- 在 `INSETS` 中设置小图位置、刻度间隔和数据。通过 `PALETTE`、`FONTS` 和 `bar()` 统一更改配色、字体与纹理。

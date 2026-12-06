# 双面板吞吐量扩展曲线 / Paired throughput scaling plots

**Paper source** — *Taming the Exponential: A Fast Softmax Surrogate for Integer-Native Edge Inference*, FPL26, p. 8, Fig. 3.

**Caption** — “Fig. 3. Aggregate softmax throughput vs. number of AMD AI Engine tiles.”

**Replica metrics** — 1037 × 248 px · ink_iou 0.9594 · mae 0.56（0–255 色阶）。

## 适用原文场景 / When to Use

当论文由单个计算单元的实测吞吐量推算多单元总吞吐量，并需要并排比较两组扩展曲线时，可用这一图式。本文中各 AIE tile 处理互相独立的 softmax 行，按行所属的 head 从本地内存读取参数，因此扩展模型无需计入 tile 间通信或同步。横轴每跨一格代表 tile 数翻倍，纵轴保持线性，方便在同一 tile 数下比较曲线高度。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | draw.py |
|---|---|---|
| AMD AI Engine tile 数量 | 横轴为 AIE count，8 至 256 的倍增刻度等距。256 是刻度，论文讨论的最大配置为 184 | X_TICKS、TILES、panel() 中的 x() |
| 以单 tile 实测值推算总吞吐量 | 每个标记的高度由 tile 数乘以单 tile 吞吐量确定，折线连接相邻配置 | SERIES 中的 rate、y(n*rate) |
| 同一 tile 数下的总吞吐量 | 两面板共享纵向比例和水平虚线，可对齐读数 | LAYOUT 中的 zero、px_per_unit |
| 截图中可辨别的两条序列 | 左侧蓝色圆点，右侧红色方点。所给段落未指明两面板各自的条件 | SERIES、PALETTE |

## 可迁移改造点 / Adaptation Guide

- 在 TILES 填入新论文的配置数，在 X_TICKS 设定横轴刻度。若配置数按固定步长递增，可将 x() 改为线性映射。
- 在 SERIES 填入有依据的单单元速率。若有逐配置实测数据，将 panel() 中的 points 改为逐点读取吞吐量，并在图注注明测量方法。本复刻的速率由截图中标记的位置估算。
- 用 LAYOUT 调整面板间距、坐标范围与裁切，用 PALETTE 和 FONTS 统一颜色与文字。本例保留了截图左侧纵轴标题及右侧曲线上端的裁切。新图可按完整标签与数据范围预留边距。

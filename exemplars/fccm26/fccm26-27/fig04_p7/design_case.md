# 共享纵轴的吞吐量扩展曲线 · Throughput scaling by precision

**来源 / Source**　*AIE4ML: An End-to-End Framework for Compiling Neural Networks for the Next Generation of AMD AI Engines*, FCCM 2026, Fig. 4, p. 7.

**原图注 / Caption**　“Fig. 4. Scaling of a single linear layer (including bias and ReLU) across increasing AIE tiles. Red dashed lines mark maximum utilization at 296 of 304 tiles (97.4% utilization).”

**复现指标 / Fidelity**　1081 × 564 px，ink_iou = 0.9226，mae = 1.86。

## 适用原文场景 / When to Use

适用于弱扩展实验。本文固定线性层、偏置与 ReLU 的计算流程，使输入规模随 AIE tile 数量同比增长，再比较三种输入精度的绝对吞吐量。并排的小图共用纵轴尺度，读者既能沿单条曲线观察资源翻倍后的收益，也能在相同 tile 数下比较精度的代价。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文语义 | 图中编码 | Python 实现 |
|---|---|---|
| 三种输入精度 | i8×i8、i16×i8、i16×i16 从左至右各占一个面板 | `SERIES`、`panel()` |
| 投入的 AIE tile 数逐级翻倍 | 横轴采用以 2 为底的对数尺度，8 至 256 等距显示 | `COUNTS`、`count_x()` |
| 线性层的绝对吞吐量 | 每个蓝点表示一个配置的 TOPs，折线连接测量点，三图共享 50、100、150 的刻度 | `SERIES`、`throughput_y()` |
| 最多使用 304 个 tile 中的 296 个 | 红色竖虚线位于 296，从零延伸到各精度的终点吞吐量。97.4% 表示空间利用率 | `COUNTS[-1]`、`PALETTE["limit"]` |
| 截图上方的表格注释说明位宽和分块配置 | 分隔线下以衬线字体排版，保留上标符号和三组分块参数 | `precision_notes()`、`TILINGS` |

## 可迁移改造点 / Adaptation Guide

替换 `COUNTS` 和 `SERIES` 时，每组吞吐量要与 tile 数逐点对应。当前红线取最后一个测量点，若新实验的利用率上限落在其他位置，应同步修改红线的横坐标与高度。`LAYOUT` 控制面板间距、零点和每 TOP 的像素高度，调整量程时一并更新 `panel()` 中的纵轴刻度。若新图独立刊出，可省略 `precision_notes()` 并缩减顶部留白。

# 同一数据集内的算法与硬件耗时对照 · Grouped execution-time bars

**论文来源 / Source**　*ImageHD: Energy-Efficient On-Device Continual Learning of Visual Representations via Hyperdimensional Computing*，FCCM 2026，Fig. 6，p. 7。

**图注 / Caption**（据第 7 页完整引文）　“Fig. 6. Execution time comparison of Spectral clustering (GPU) and our hardware-efficient kMeans++ consolidation algorithm on GPU and FPGA.”

**复现指标 / Fidelity**　855 × 451 px，ink_iou = 0.9722，mae = 0.82。

## 适用原文场景 / When to Use

当论文用同一批数据集说明两步优化的效果时，可将三种配置并列。这里先比较同在 GPU 上运行的谱聚类与 k-means，再比较 GPU 与 FPGA 上的 k-means。每组都保留这两个相邻比较，读者可以逐个数据集核对耗时差异。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图形编码 | 对应代码 |
|---|---|---|
| 整个持续训练流中的聚类总耗时 | 纵轴以秒为单位，柱顶标注一位小数 | `DATA`、`time-axis`、`value-labels` |
| CIFAR-10、CIFAR-100、CORe50 | 每个数据集占一个横轴位置，组内三柱共享零基线 | `DATA`、`LAYOUT["group_step"]` |
| GPU 上更换聚类算法，原文报告平均加速约 8–9 倍 | 蓝柱为谱聚类基线，紧邻的红柱为 k-means。以 CIFAR-10 为例，29.2 s 降至 3.4 s | `SERIES` 中的 `spectral`、`gpu` |
| 同一 k-means 方法移至 FPGA | 每组右端绿柱与红柱配对，三个绿色数值标签均为 0.2 s | `SERIES` 中的 `fpga`、`PALETTE` |

## 可迁移改造点 / Adaptation Guide

- 在 `DATA` 中替换数据集及耗时，确保每个耗时元组与 `SERIES` 的方法顺序一致。在 `SERIES` 中编辑图例名称和起始位置。
- 用 `LAYOUT` 的 `ymax`、`ticks` 设置量程与刻度，用 `bar_width`、`first_center`、`group_step` 调整组内和组间距离。
- 原图中 0.2 s 柱的可见高度约为 6 px。复现用 `min_bar_px` 匹配这处细节，数值标签始终读取原始耗时。新图若要求柱高严格按比例绘制，将该值设为 0。
- 在 `PALETTE` 与 `FONTS` 中统一修改配色和字体。更换计量单位时同步更新纵轴标题与数值格式。

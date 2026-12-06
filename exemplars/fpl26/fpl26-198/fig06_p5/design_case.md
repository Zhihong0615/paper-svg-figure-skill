# 固定批量下的图规模与延迟 · Paired graph-size latency plots

**Paper** — *DGNNFlow: A Streaming Dataflow Architecture for Real-Time Edge-based Dynamic GNN Inference in HL-LHC Trigger Systems*, FPL 2026, Fig. 6, p. 5.

**Original caption** — “Fig. 6. E2E Latency per graph by Numbers of Nodes and Edges”

**复刻验证** — 1058 × 480 px，ink_iou = 0.9370，mae = 0.87（RGB 通道范围 0–255）。

## 适用原文场景 · When to Use

当段落讨论固定批量下输入规模如何影响不同实现的推理耗时，且规模可用两个变量描述时，可采用并列曲线图。本文在 batch size 1 下分别按节点数和边数观察单图延迟。两个面板中，红色和橙色 CPU 曲线均随规模上升，读者可在同一纵轴尺度上与 GPU、FPGA 对照。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文或图注概念 | 视觉编码 | Python 实现 |
|---|---|---|
| Nodes and edges | 左图横轴为节点数 N，右图为边数 E，各有独立的线性刻度 | `PANELS`、`SAMPLES` |
| Batch size 1 | 两个面板的标题都标明相同的批量条件 | `panel()` |
| E2E latency per graph | 共享对数纵轴，单位为 ms/graph，1 ms 处有水平参考线 | `latency_y()`、`LAYOUT` |
| CPU latency increases steadily | 红色优化 CPU 和橙色基线 CPU 曲线连接各规模对应的延迟值 | `LATENCIES`、`PALETTE` |
| GPU 与 FPGA 对照 | 青色和蓝色区分两种 GPU 软件实现，绿色标识 FPGA；跨面板颜色一致 | `METHODS`、`PALETTE` |
| 同一实现的延迟统计 | 同色实线表示中位数 p50，虚线表示均值 mean，独立线型图例适用于全部实现 | `panel()`、`legend()` |

## 可迁移改造点 · Adaptation Guide

1. 在 `SAMPLES` 中替换横轴采样位置，在 `LATENCIES` 中按相同顺序填写每种实现的 p50 和 mean 数组。复刻数据由论文图中的矢量顶点换算，迁移到新实验时使用实测统计值。
2. 在 `PANELS` 修改变量名、刻度和间距，在 `panel()` 的标题中更新批量条件。若改变纵轴范围，同时更新 `LAYOUT` 的对数标尺与 `y_label()` 对应的刻度标签。
3. 在 `METHODS` 与 `PALETTE` 中更新方法、图例位置和颜色，在 `FONTS` 中统一调整文字。运行 `python3 draw.py` 重新生成可编辑 SVG。

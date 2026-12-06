# 跨平台延迟比较 · Grouped latency bars with an FPGA reference line

**来源 / Source**　DGNNFlow: A Streaming Dataflow Architecture for Real-Time Edge-based Dynamic GNN Inference in HL-LHC Trigger Systems，FPL 2026，第 5 页。原图注为 “Fig. 5. Average E2E Latency per graph by Batch size”。参考截图上方包含相邻的 Table I，复刻保留其露出的表号、标题及资源数据。

**复刻指标 / Fidelity**　1059 × 704 px，ink_iou **0.9419**，mae **2.06**（RGB 通道值范围 0–255）。

## 适用原文场景 / When to Use

当论文同时报告单事件响应时间与批处理收益时，可用此图呈现两者的关系。HL-LHC 触发系统以单事件为主要比较点。在 batch 1，GPU 优化版每图耗时 0.94 ms，高于 DGNNFlow 的 0.36 ms。在 batch 4，GPU 优化版降至 0.24 ms。水平参照线让读者看到这种相对关系随批量大小发生的变化。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 入口 |
|---|---|---|
| 平均 E2E 延迟包括推理，以及适用平台的主机与设备间传输。各平台均排除输入图构建时间 | 统一纵轴，以 ms / graph 表示。柱顶数字给出绝对延迟 | `ycoord()`、`latency_chart()` |
| GPU 的批量大小为 1、2、4、8，每个批量均有基线版与优化版 | 四组并列柱，蓝色对应基线，青绿色对应优化版 | `BATCHES`、`PALETTE` |
| CPU 两种软件版本均在 batch 1 测量 | 横轴末端单设 CPU 组，橙、红两柱与 GPU 共用纵轴 | `BATCHES`、`legend()` |
| DGNNFlow 在 batch 1 达到 0.36 ms | 绿色水平线将这一次测量延伸为跨组参照。斜标签括号内给出软件延迟与 FPGA 延迟之比 | `FPGA_MS`、`bar-annotations` 组 |
| AMD Alveo U50 的可用资源与实际用量 | 上方表格逐列对齐 LUT、寄存器、BRAM、DSP 的两项数值 | `TABLE`、`resource_table()` |

## 可迁移改造点 / Adaptation Guide

- 更新 `BATCHES` 中的组名、延迟和相对倍数，并更新 `FPGA_MS`。倍数应由原始精度的数据计算，舍入后再显示。
- 依新数据范围调整 `LAYOUT` 中的纵轴比例、零点位置、组距和柱宽。本截图纵轴下端高于零。迁移时可把 `zero_y` 设为绘图区底边，并相应调整刻度。
- 在 `PALETTE` 和 `legend()` 中同步更新平台配色和名称。若需展示另一款芯片，在 `TABLE` 中替换资源数据，并更新 `resource_table()` 的标题及 `LAYOUT` 中的表格列界。

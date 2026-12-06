# 跨时钟域的 FPGA 叠加处理器架构图 · Cross-domain FPGA overlay architecture

**论文**　*SkipOPU: An FPGA-based Overlay Processor for Large Language Models with Dynamically Allocated Computation*，FPL 2026，图 2。

**原图注**　“Fig. 2. Architectural overview of the SkipOPU framework with heterogeneous frequency domains. (MIG: Memory Interface Generator)”

**复刻指标**　1823 × 832 px，ink_iou = 0.9598，mae = 3.52。

## 适用原文场景 · When to Use

当架构概述需要同时回答“CPU 如何把模型转成指令”和“指令与数据如何到达 FPGA 计算单元”时，可将主机处理链放在左侧，将片上数据通路放在右侧。若存储接口与计算阵列运行在不同频域，跨域队列的位置和读写方向也应能从同一张图中读出。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

所给正文摘句介绍了面向 SkipGPT-style models 的总体架构和 CPU host。异构频域与 MIG 的释义来自图注，具体部件及连线按图 2 的标注复现。

| 论文或图中概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| CPU host 接受模型配置与参数 | 左侧灰框内两列浅蓝步骤向下推进，汇合于指令页叠 | `host_panel()`, `STAGES` |
| 主机与加速器的接口 | PCIe、MIG 与纵向 AXI 总线使用同一橙色，空心箭头标出接口方向 | `memory_interfaces()` |
| Heterogeneous frequency domains | 粉色区域包住 HBM 与 DMA，浅灰区域承载计算和缓冲模块 | `LAYOUT['high']`, `LAYOUT['low']` |
| 跨域读写 | 两组分格 FIFO 穿过色块边界。写路径向上指向 DMA Write，读路径从 DMA Read 向下 | `dma_fifos()` |
| 混合精度计算及局部数据流 | 黄色 PE Array 与蓝色 Tile-based NPE 并置，实心箭头连接绿色端口、计算单元和缓冲区 | `accelerator()` |

## 可迁移改造点 · Adaptation Guide

- **换主机流程**　改 `STAGES` 的双列文字。增减步骤时，同步调整 `host_panel()` 中各行文字基线、流程框高度及指令页位置。
- **换片上架构**　在 `accelerator()` 的 `blocks` 中改模块名、外框和标签，再将相邻箭头端点移到新边界。
- **换存储通道**　在 `dma_fifos()` 中改两组 FIFO 的通道数与起点，通过 `LAYOUT['fifo_pitch']` 调整间距，并对齐 DMA 和缓冲区。
- **换版式或主题**　用 `LAYOUT` 设置画布与频域边界，用 `PALETTE`、`FONTS` 统一配色和字体。

# NPU 核心微架构 · Control and data paths within an NPU core

**来源 / Source** — *PyTorchSim: A Comprehensive, Fast, and Accurate NPU Simulation Framework*, MICRO 2025，图 2。  
**原图注 / Caption** — “Figure 2: NPU core microarchitecture model.”  
**复现指标 / Fidelity** — 1127 × 524 px，ink IoU **0.9910**，MAE **4.29**（RGB 通道范围 0–255）。

## 适用原文场景 / When to Use

当段落同时介绍核心由哪些执行单元构成，以及指令如何在这些单元之间搬运数据时，可采用这种微架构图。从左侧向量寄存器沿 VCIX 向右可读出激活值和权重的两条输入路径，从右侧输出端沿反向箭头可读出结果如何返回寄存器。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文中的概念或动作 | 图中编码 | Python 绘制位置 |
|---|---|---|
| 通用核心包含标量、向量和数据流矩阵单元 | 外框圈定一个核心。标量单元位于左上，向量单元与矩阵单元分列两侧 | `LAYOUT["frame"]`、`draw()` |
| 向量单元索引满足 0 ≤ i < N，各单元具有本地暂存空间 | 以 0、1、N-1 和水平省略号压缩重复结构。每列保留 VFU、VRF、Spad mem. 及列内双向连接 | `LAYOUT["lanes"]`、`vector_unit()` |
| DMA 在内存与片上暂存空间之间搬运数据 | 跨列的 DMA interface 与各列 scratchpad 通过竖向双向箭头相连 | `LAYOUT["dma"]`、`arrow()` |
| ivpush 与 wvpush 分别推入激活值与权重 | VCIX 右侧配置两行 Serializer，以括号标出负载类型，两路箭头均指向 Dataflow unit | `dataflow_bank()` 的 input、weight 分支 |
| vpop 从输出 FIFO 取回结果，写入目的向量寄存器 | Deserializer (output) 位于每组底行，箭头向左，经 VCIX 返回寄存器侧 | `dataflow_bank()` 的 output 分支、`register-bus` 组 |

## 可迁移改造点 / Adaptation Guide

- **改变并行度**时，修改 `LAYOUT["lanes"]` 的横坐标与索引、`LAYOUT["banks"]` 的纵向偏移，同步调整省略号、寄存器总线端点和外框。
- **改变操作语义**时，在 `dataflow_bank()` 中成组修改 FIFO 名称、负载标签和箭头方向。替换向量单元的内部层次可编辑 `vector_unit()` 中的模块列表。
- **替换术语或版式**时，修改 `PALETTE`、`FONTS` 和 `LAYOUT`。原图标签在 `TEXT_FIT` 中保留逐字排印位置，新标签自动居中。右边缘的 `page-remnants` 是原裁图中的相邻页面文字残片，新图可省略该组。

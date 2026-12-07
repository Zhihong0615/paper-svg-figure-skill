# 系统总览与代表核放大图 · Accelerator overview with core detail

**论文来源**　*Oaken: Fast and Efficient LLM Serving with Online-Offline Hybrid KV Cache Quantization*，ISCA 2025，第 8 页。

**原图注**　“Figure 8: Overall Oaken accelerator architecture.”

**复刻指标**　1039 × 380 px，ink_iou = 0.9885，mae = 2.93。

## 适用原文场景 · When to Use

当架构段落先交代多个计算核如何共享片上互连、访问内存并与主机通信，再说明单核如何支持端到端推理时，可采用这种双尺度布局。左图回答“哪些模块彼此连接”，右图回答“一个核里有哪些单元”。只展开一个代表核，就能在同一幅图中保留系统拓扑与核内分工。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应代码 |
|---|---|---|
| 内存控制器读取模型参数与 K/V，并将 K/V 写回设备内存 | 顶排重复的灰色 MC 框通过双向箭头连接互连条，省略号表示重复实例 | `LAYOUT["controllers"]`、`double_arrow()` |
| PCIe 主机接口与主机系统通信 | Host Interface 独立成框，与 MC 并列，占用单独的互连接口 | `LAYOUT["host"]`、`LAYOUT["upper_links"]` |
| 多个计算核共享互连，支持端到端 LLM 推理 | Interconnect 横贯底排蓝色 Core 的上方，每个核各有一条双向连接 | `LAYOUT["bus"]`、`LAYOUT["cores"]`、`LAYOUT["lower_links"]` |
| 图中给出的单核组成 | 从末端 Core 的右上、右下角引出灰线。放大框内以白色表示控制和寄存器单元，以黄色并列呈现向量、矩阵处理功能 | `compute_core()`、`UNITS` |
| KV cache 量化在核内的位置 | 黑色 DMA 区内纵向排列蓝色 Quant. Engine、绿色 Dequant. Engine 与紫色 MMU，包含关系由外框直接表达 | `LAYOUT["dma"]`、`ENGINES`、`PALETTE` |

## 可迁移改造点 · Adaptation Guide

- 改变系统规模时，在 `LAYOUT` 中调整控制器、核与对应箭头的位置；原图的两个省略号在 `accelerator()` 内定位。
- 替换单核架构时，在 `UNITS` 中设置模块边界、配色和各行标签基线，在 `ENGINES` 中调整 DMA 内的子模块。放大引线的端点随末端核横坐标及放大框边界定位。
- 用 `PALETTE` 调整模块类别色，用 `FONTS` 设置新标签的默认字体和字号。`TEXT_METRICS` 保存原图标签的字距与基线微调，新名称会自动使用居中排版。

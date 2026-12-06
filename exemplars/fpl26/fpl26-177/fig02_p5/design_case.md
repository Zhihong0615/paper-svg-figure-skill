# 系统架构与计算单元展开图 · Architecture and PE dataflow

**来源 / Source**　*FlexViT: A Flexible FPGA-based Accelerator for Edge Vision Transformers*，fpl26，Figure 2。原图注为 “Fig. 2: FlexViT architecture and computational flow.”

**复现指标 / Fidelity**　1003 × 1204 px，ink_iou = 0.9691，mae = 2.73。

## 适用原文场景 · When to Use

当论文既要交代数据在主机、存储与计算模块之间如何传递，又要说明计算单元怎样逐步产生结果时，可采用这组上下分图。上图回答“由哪些模块协作”，下图沿其中一个 PE 的操作数、乘积和累加结果展开。所给论文上下文仅含标题与图注，下表中的部件和连线细节取自原图。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 概念 | 视觉编码 | 对应实现 |
|---|---|---|
| FlexViT architecture | CPU 灰色竖栏位于 FPGA 边框外，读模块、GEMM Engine、Scheduler 与 PPU 位于框内 | `architecture()`、`LAYOUT` |
| 输入、权重与偏置的传输 | 三个读取框纵向对齐，黑色箭头由 CPU 分别指入，粉色箭头由调度信号线分支 | `READERS`、`arrow()` |
| GEMM 的片上计算 | 深蓝缓冲区贴近 PE Array 的上、左两边，蓝色箭头标明存储传输方向 | `gemm-engine` 组 |
| Computational flow | 下图将 PE 展开为乘法器与累加器，输入与权重分别汇入乘法器，结果向下送至 PPU | `computational_flow()` |
| 分步累加 | 累加器右侧表格沿横轴排列计算步，列内上下对齐步号与对应状态 | `STEPS`、`step_table()` |

## 可迁移改造点 · Adaptation Guide

- 更换硬件时，在 `LAYOUT` 调整模块位置和尺寸，在 `READERS` 更换数据名称和连接高度。同步调整 `architecture()` 中相应箭头端点。
- 更换算子时，在 `computational_flow()` 修改操作数、计算阶段、输出标签及连线。在 `STEPS` 修改步号与状态，在 `LAYOUT["columns"]` 配置对应列边界。
- 用 `PALETTE` 和 `FONTS` 控制色彩与字体。若改变传输类型，同时修改 `legend` 组中的示例箭头和标签。

# 跨层引擎流水线调度图 · Layer-overlapped engine schedule

**来源 / Source** — *GraphLeap: Decoupling Graph Construction and Convolution for Vision GNN Acceleration on FPGA*, FCCM 2026, Fig. 4.

**原图图注 / Caption**

> Fig. 4: Pipeline of the FPGA accelerator for end-to-end ViG inference, demonstrating how the tasks for the Graph Construction Engine and Feature Update Engine are scheduled for layers in Vision GNN.

**复现指标 / Fidelity** — 1014 × 436 px，ink_iou = 0.9937，mae = 2.60。

## 适用原文场景 / When to Use

当论文需要解释多个引擎如何在同一阶段处理不同层的工作时，可用阶段列呈现并行关系。例如在 Stage ℓ+1，硬件预取第 ℓ+2 层的参数，同时从 X(ℓ) 构建 G(ℓ+1)，并将特征从 X(ℓ) 更新为 X(ℓ+1)。读者纵向看同一阶段的任务，横向追踪各引擎的层号变化。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 源码入口 |
|---|---|---|
| 端到端 ViG 推理的阶段顺序 | 顶部时间轴、五列阶段标题和四条竖向分隔线 | `time-axis`、`LAYOUT["columns"]`、`LAYOUT["separators"]` |
| 输入读取、参数预取、输出写回 | 第一行绿色框，W 与 b 的层号指明预取对象 | `memory`、`formula()` |
| Graph Construction Engine | 橙色框给出待构建的图 G 及输入特征 X | `graph`、`draw_stage()` |
| Feature Update Engine | 蓝色框内的箭头连接更新前后的 X；首个蓝框比首个橙框晚一列 | `feature`、`update_arrow()` |
| 输入和输出阶段的计算 | 首尾两列的粉色框分别列出 Conv Stem、BN、GELU 和 Global Average Pooling | `boundary`、`draw_stage()` |

## 可迁移改造点 / Adaptation Guide

- 在 `draw_stage()` 中替换任务名称、阶段分支和标签位置，通过 `formula()` 的 `offset` 调整预取、建图与更新之间的层号差。
- 调整 `LAYOUT` 中的列位置与宽度、行位置与高度及分隔线。增减阶段时同步更新阶段 ID、标题和任务分支。
- 用 `PALETTE` 更换各类任务的填充和边线色，用 `FONTS` 统一正文与数学字形。

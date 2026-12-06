# FPGA 实现布局与资源利用率｜FPGA floorplan and utilization table

**来源 / Source**　*LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs*, FCCM 2026, Fig. 10, p. 8.

**原图图注 / Caption**　“Fig. 10. LUT-LLM implementation layout on AMD V80 FPGA, resource utilization, and clock frequency.”

**复刻指标 / Fidelity**　969 × 435 px，ink_iou = 0.9787，mae = 6.58。布局图中的细粒度单元以参数化几何近似，误差主要集中在蓝橙交界处和布线细节。

## 适用原文场景 / When to Use

当实现结果段同时回答“各计算模块放在哪里”和“实现后达到多少频率、占用多少资源”时，将布局图与数值表并排。本例左图呈现 LUT-LLM 各引擎在 AMD V80 上的分布，右表支持读者核对 250 MHz 时钟和 80.2% 的 CLB 利用率。对于资源比例，保留原表精度，例如 LUT 为 52.7%。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 源码入口 |
| --- | --- | --- |
| AMD V80 上的物理布局 | 深色器件底图、分区线和坐标标签提供位置参照 | `fabric()`, `floorplan()` |
| SwiGLU & RMSNorm、Dataflow Attention Engine、2D LUT PSum Engine、BPCSU | 左上四色图例标识模块，左下同色系区域显示其空间分布 | `LEGEND`, `PALETTE`, `modules()` |
| 实现频率 250 MHz | 表首两行给出设备名称和工作频率 | `ROWS`, `table()` |
| LUT、FF、BRAM、URAM、DSP 与 CLB 占用 | 每类资源占一行，数量和百分比置于同一单元格，单位 K 随行名标出 | `ROWS` |

## 可迁移改造点 / Adaptation Guide

- **换器件或实验结果**　修改 `ROWS` 中的器件、频率、资源单位和数值。保留绝对量与百分比的对应关系。
- **换模块或布局**　更新 `LEGEND` 和 `PALETTE`，按新布局修改 `modules()` 的区域与 `channels()` 的布线区段。器件网格在 `fabric()` 中配置。用于发表时，细粒度放置应取自该设计的实际布局数据。
- **换版面**　通过 `LAYOUT` 调整画布、布局图视口、表格列边界与行高，通过 `FONTS` 调整字号。运行 `python3 draw.py` 可重新生成可编辑 SVG。

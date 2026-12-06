# 硬件结构、向量配对与流水调度｜Architecture, vector pairing, and pipeline overlap

**来源 / Source**　TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs，FPGA 2026，Figure 4。

**原图注 / Caption**　“Figure 4: Overview of TLMM hardware components and dataflow. (a) The TLMM-FUSE unit design. (b) The comparison of different RoPE operations. (c) The dataflow execution schedule.”

**复刻指标 / Fidelity**　1104 × 1227 px，ink_iou = 0.9875，mae = 3.50（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当论文需要同时回答“计算在哪个模块执行”“一次运算的两个输入从哪里取”“哪些阶段能够重叠”时，可用这一组合图。主图沿数据通路说明硬件组成，左下用同一组 P1–P8 展示重排前后的配对变化，右下用错位色块展示执行次序与重叠关系。所给论文上下文仅含图注，下面的具体编码取自图内标注。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 概念 | 视觉编码 | Python 实现 |
|---|---|---|
| TLMM-FUSE unit design | 以地址端口为起点，沿带箭头的总线标出 FP16、INT8 和 INT32 的传输位置，量化与反量化单元分置上下 | `buses`、`ports_quant` |
| Table-lookup matmul | 加减树产生预计算结果，叠放的绿表表示多张查找表，WBMU 的扇出箭头表示访问，读出端连接累加器 | `lookup`、`operator`、`wire` |
| Fused elementwise operations | 粉色外框内并置奇偶项旋转、旁路、SiLU 与加法通道，底部仲裁器连接各通道 | `fuse` |
| Comparison of RoPE operations | 相同编号表示一对元素，黄、粉两色保留其来源；上行括线跨越两个流向量，下行括线缩短至同一向量内的相邻配对 | `rope` |
| Dataflow execution schedule | 从 LOAD 至 WRITE BACK，每个阶段向右下错开；相邻阶段的水平交叠表达可重叠执行 | `STAGES`、`schedule` |

## 可迁移改造点 / Adaptation Guide

- **换计算单元**　从 `LAYOUT` 修改模块外框，在 `fuse` 和 `lookup` 中调整计算块、表列及连线，再同步更新 `LABELS` 的文字和基线坐标。
- **换向量布局**　用 `LAYOUT['stream_origins']` 和 `cell_pitch` 控制流的起点与元素间距，在 `rope` 中替换编号、颜色和配对括线。比较前后保留同一套编号，读者即可追踪同一对元素。
- **换执行顺序**　修改 `STAGES` 的名称、起点、宽度及颜色。若需表达实测周期，可把横坐标和宽度映射到统一的周期刻度。
- **换出版样式**　通过 `PALETTE` 和 `FONTS` 统一配色与字体。新图可省去 `crop_margins`，该函数仅用于保留本参考图的页眉裁切边缘。

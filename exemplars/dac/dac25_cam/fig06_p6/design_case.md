# 可配置 CAM 与访存流水线 · Configurable CAM accelerator

**论文来源**　*Configurable DSP-Based CAM Architecture for Data-Intensive Applications on FPGAs*，DAC 2025，第 6 页。  
**原图注**　“Fig. 6: System architecture of CAM-based triangle counting.”  
**复现指标**　1029 × 474 px，ink_iou = 0.9505，mae = 2.65（RGB 通道取值 0–255）。

## 适用原文场景 · When to Use

当论文用一个具体应用说明可配置硬件如何工作时，可将编译期参数、运行时控制和数据通路放在同一张图中。本例从一条边的两个端点出发，依次读取顶点元数据和邻接表，再展示两份邻接表如何参与 CAM 的更新与搜索。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文或图中概念 | 视觉编码 | Python 绘图入口 |
|---|---|---|
| 32 位数据、块大小 128、二值 CAM、优先级编码 | 左侧参数卡用橙色斜体写参数名、黑色写取值，细橙箭头指向 CAM。图内还列出单元大小 8192。 | `SETTINGS`、`settings()`、`connections()` |
| 三个用户内核依次加载边、顶点偏移与长度、邻接表 | 三个等高白框横向排列，黑色箭头表示级间传递 | `KERNELS`、`kernel-dataflow` 组 |
| 顶点长度参与运行时配置 | 中间内核上方的橙色折线通向 CAM，旁注 CAM depth = Lₐ | `connections()`、`math_label()` |
| 两份邻接表分别用于更新和搜索 | 从邻接表内核引出两条独立黑线，在箭头旁标出 Listₐ / Update 和 Listᵦ / Search | `connections()` |
| 片外存储与加速器的边界 | 灰色存储条位于虚线框外，三个蓝色上箭头把读取的数据与各内核对齐 | `LAYOUT`、`bus()`、`memory-operands` 组 |

正文还给出 512 位系统输入总线宽度。图 6 仅用宽箭头表示访存接口，32 位标注对应参数卡中的数据宽度。

## 可迁移改造点 · Adaptation Guide

- **替换硬件配置**　修改 `SETTINGS` 中的名称、数值与位置。跨行编码说明在 `settings()` 中设置。
- **调整流水级**　修改 `KERNELS` 中的框宽、标签与访存端口位置，同步更新 `connections()` 的连线端点以及 `build()` 中的操作数标注。
- **调整版式**　通过 `LAYOUT` 设置画布、系统边界、计算单元及存储条尺寸。通过 `PALETTE` 和 `FONTS` 统一配色与字体。

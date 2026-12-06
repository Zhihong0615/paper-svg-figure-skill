# 主机–FPGA 加速器架构总览 / Host–FPGA accelerator overview

**论文来源**　FCCM 2026，*ImageHD: Energy-Efficient On-Device Continual Learning of Visual Representations via Hyperdimensional Computing*，第 4 页，图 1。  
**原图图注**　“Fig. 1. Overview of ImageHD accelerator.”  
**复现指标**　930 × 634 px，ink_iou = 0.9883，mae = 3.09（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当架构段落先介绍加速器的任务，再列举专用计算单元并逐一展开时，可用此图建立阅读顺序。ImageHD 的段落列出端侧持续视觉学习所用的五个单元。嵌套边界表达单元的归属，双向箭头交代主机、设备与存储器之间的连接。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文或原图概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 主机处理器与主机内存 | 顶部实线框内放置两个蓝色模块，以双向箭头连接 | `LAYOUT["host"]`、`processor`、`host_ddr`、`bus()` |
| FPGA 加速器承担端侧计算 | 下方设备通过竖向 PCIe 双箭头连接主机，浅绿色虚线框划定 FPGA 范围 | `LAYOUT["device"]`、`LAYOUT["platform"]`、`dashed_frame()` |
| 五个专用计算单元 | 点线框圈出计算引擎。四个横向模块排成两列，CMU 纵跨两行 | `UNITS`、`LAYOUT["engine"]`、`LAYOUT["cmu"]` |
| 片上存储与设备 DDR | 两个竖向模块分处 FPGA 虚线边界两侧，以水平双箭头连接 | `LAYOUT["sram"]`、`LAYOUT["ddr"]`、`bus()` |

正文将第四个单元称为 *Hyperdimensional Classifier Unit (HCU)*，原图标为 *Hyperdimensional Learning Unit (HLU)*。复现保留原图的 HLU 标签。图中 HEU 的措辞也沿用 *Encoder*，正文为 *Encoding*。

## 可迁移改造点 / Adaptation Guide

- 替换功能单元时，编辑 `UNITS` 中的标识、坐标与分行文字。改变单元数量后，同步调整 `LAYOUT` 的引擎边界、模块尺寸与 CMU 高度。
- 更改主机与存储拓扑时，在 `build()` 中调整分组归属。用 `bus()` 的中心、长度和旋转角对齐连接端点。
- 调整画幅、主色与字号时，分别修改 `LAYOUT["canvas"]`、`PALETTE` 与 `FONTS`。运行 `python3 draw.py` 重新生成可编辑 SVG。

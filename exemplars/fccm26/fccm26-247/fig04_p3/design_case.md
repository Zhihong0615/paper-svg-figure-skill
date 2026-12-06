# 分模式着色的桶形移位器 · Mode-coded barrel shifter

**论文来源**　*TransDot: An Area-efficient Reconfigurable Floating-Point Unit for Trans-Precision Dot-Product Accumulation with Emerging AI Formats*，FCCM 2026，图 4，第 3 页。

**Figure caption**

> Fig. 4: Reconfigurable barrel shifter architecture. Blue regions indicate additional hardware enabling two half-width modes, while red regions show further extensions supporting four quarter-width modes. sh: shift amount signals; In quarter mode, mode[1:0]=2’b11; in half mode, mode[1:0]=2’b10

**复现指标**　769 × 432 px，ink_iou = 0.9899，mae = 2.70（RGB 通道值范围 0–255）。

## 适用原文场景 · When to Use

当段落用小位宽实例解释多精度数据通路，并以新增多路选择器的数量估算面积开销时，可采用这种图式。读者可以沿单个位的连线从输入追踪到输出，也可以逐行数出基线硬件，再按颜色定位支持更窄分区所需的选择器。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| 8 位实例 | 顶部输入与底部输出均从左向右按位号 7 至 0 排列 | `labels()`、`LAYOUT["inputs"]` |
| 基线为 n log₂(n) 个 2:1 选择器 | 3 行各 8 个灰色梯形，共 24 个。斜向连线显示各级可选的 1、2、4 位偏移 | `mux_bank()`、`datapath()` |
| 两个半宽分区，模式码 10 | 蓝色侧向选择器位于分区边界，蓝线引出模式与移位控制信号 | `half-width-controls` 组 |
| 四个四分之一宽分区，模式码 11 | 粉红侧向选择器与红色控制线显示进一步细分所需的硬件 | `quarter-width-controls` 组 |
| sh 表示移位量 | 右侧 sh0[0] 至 sh0[2] 与三级对齐，顶部标出其余分区的移位信号 | `labels()`、`controls()` |

## 可迁移改造点 · Adaptation Guide

- **更换位宽**时，先按位数和级数设置 `LAYOUT["inputs"]` 与 `LAYOUT["stages"]`，再同步调整 `datapath()` 中的跨位连线、补零分支和 `labels()` 中的端口编号。
- **更换分区方式**时，在 `controls()` 中重定位分区边界、控制线和接点。复用 `side_mux()`，通过方向参数选择窄边朝向。
- **调整版面**时，用 `LAYOUT` 中的面板、梯形尺寸和线宽保持几何一致性，用 `PALETTE` 与 `FONTS` 统一模式色和文字。

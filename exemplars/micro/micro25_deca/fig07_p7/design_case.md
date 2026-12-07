# 双缓冲下的核–加速器协同处理 / Double-buffered tile processing

**来源 / Source**  
*DECA: A Near-Core LLM Decompression Accelerator Grounded on a 3D Roofline Model*, MICRO 2025, Figure 7.  
**图注 / Caption**　“DECA-CPU core cooperative tile processing.”  
**复刻精度 / Fidelity**　1003 × 511 px · ink_iou = 0.9960 · mae = 1.74（8 位 RGB）。

## 适用原文场景 / When to Use

当论文解释两个硬件单元如何利用双缓冲重叠相邻数据块的处理时，可用一张架构快照呈现数据位置、处理步骤和控制反馈。本例中，CPU 用 AMX 计算上一块，DECA 同时解压当前块。CPU 完成计算后写入下一块的元数据，触发新的取数。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | 绘图入口 |
|---|---|---|
| DECA 与 CPU 分工 | 淡绿区域包围加载器、向量流水线和输出寄存器。CPU 位于下方区域外 | `LAYOUT["deca"]`、`MODULES` |
| 硬件双缓冲 | 左右两列各有上下两个槽位，分别标出 Loader 1/2 和 TOut Reg 1/2 | `MODULES` 中的 `buffer` 条目 |
| D1 加载、D2 解压、D3 写出 | 从左侧存储层次经 Loader 1 和 Vector Pipeline 到 TOut Reg 1。橙色 Tile i 标明沿途处理的是同一块 | `LINKS`、`STEPS`、`PALETTE["current"]` |
| C1 读取、C2 计算 | 实线从 TOut Reg 2 指向 CPU，两端均用蓝色 Tile i-1 表示上一块 | `output-to-core`、`previous`、C1/C2 |
| C3 请求下一块 | 从 CPU 返回 Loader 2 的虚线表示地址和长度元数据。绿色 Tile i+1 指明被请求的下一块 | `core-to-loader`、`next`、C3 |

## 可迁移改造点 / Adaptation Guide

1. 编辑 `MODULES` 的标题、坐标、数据块标签和颜色键以替换硬件单元。用 `LAYOUT` 统一调整模块、内部色块及区域尺寸。
2. 按正文中的动作顺序修改 `LINKS` 的起点、折点和终点。最后一个布尔值控制虚线，可用于区分元数据传递与数据搬运。
3. 将 `STEPS` 的编号和位置对应到新正文，并同步更新 `draw()` 中的编号文字偏移。修改 `PALETTE` 和 `FONTS` 可统一更换配色、字体及字号。

# 从逻辑寄存器到 SRAM 位线与跨阵列布局

**Archetype** · Logical register file → bit-line layout → multi-array register span  
**Source** · *Multi-Dimensional Vector ISA Extension for Mobile In-Cache Computing*, HPCA 2025, Fig. 2.

> Fig. 2. (a) MVE operates on N long-vector in-cache registers. (b) In-cache data elements and SIMD lanes use the vertical data layout of bit-lines. (c) An in-cache physical register spans all compute-capable SRAM arrays.

**Final metrics** · 1065 × 613 px · ink_iou **0.9658** · mae **2.79**.

## 适用原文场景 · When to Use

当论文需要解释“一条长向量寄存器的数据究竟放在哪里”时，可按三个尺度展开。先在寄存器文件中找到一个 SIMD lane，再沿单个阵列的位线读取一个元素的各个位，最后展示同一寄存器在多个阵列中所占的位置。若原文讨论寄存器数量如何受字线数和数据宽度限制，第二幅图还能说明一个寄存器为何会占用多条字线。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| N 个长向量物理寄存器 | 每一横条表示一个 PR，绿、紫、蓝对应首项、次项和末项。行内分格表示元素位置 | `logical()`、`LAYOUT["register_rows"]` |
| 同一 SIMD lane | 洋红色竖向虚线框圈出不同 PR 中相同的元素位置 | `logical()` 中的 `dashed_box()` |
| 元素转置后沿位线存储，以支持位串行运算 | 同色圆点沿竖直位线叠放。颜色承接逻辑视图，右侧大括号标出 PR 占用的字线范围 | `physical()`、`BIT_ROWS` |
| 字线选择 | 地址箭头进入棕色行译码器，阵列中的横线对应字线 | `arrow()`、`decoder()`、`LAYOUT["wordlines"]` |
| 一个 PR 跨越所有可计算 SRAM 阵列 | 黑色虚线框连续穿过多个阵列的同一行带，末端标注 PR 下标 a | `architecture()`、`LAYOUT["arrays"]` |

## 可迁移改造点 · Adaptation Guide

- **更换寄存器组织** — 在 `PALETTE` 和 `register_rows` 中设置寄存器颜色与位置，同步更新 PR 下标及 lane 框的范围。
- **更换元素位宽** — 联动修改 `BIT_ROWS`、`wordlines` 和右侧括号的高度。若要比较不同位宽，可保持字线总数固定，用每个 PR 占用的行数表现容量约束。
- **更换阵列拓扑** — 编辑 `arrays` 中的译码器位置、阵列宽度及编号，将 `architecture()` 内横向虚线框的端点移到新的末阵列之后。
- **复用构图** — `FONTS` 控制字号。原图上沿有裁切，`crop_top` 保留了该边界。用于新图时，按新标题的位置留出顶部空间。

# 两级递推之间的正交缓冲分区 / Orthogonal buffer partitioning between recurrence steps

**来源 / Source**　FPGA ’26，*SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry*，第 8 页，图 8。

**图注 / Caption**　“Figure 8: HRR steps input and output partitioning requirements.”

**复现精度**　1029 × 460 px，ink_iou = 0.9748，mae = 1.68（RGB 通道，0–255）。

## 适用原文场景 / When to Use

当相邻计算阶段共享同一张量，但生产者写入一组并行结果的方向与消费者并行取数的方向正交时，可用此图解释中间缓冲为何需要沿两个维度分区。读者可以在同一张网格上直接比较一次写入与一次读取覆盖的元素。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | draw.py 对应位置 |
|---|---|---|
| 第一步沿 e0 并行计算，逐个 f0 迭代 | 输入矩阵的顶括号标 e0，侧括号标 f0。金色横条标出固定 f0 时一起读取的数据 | `LAYOUT["buffers"]` 的 input、`brace()` |
| (e0\|f0) → (ab\|f0) 产生中间结果 | 灰框标出变换，红箭头指向中间网格顶行，表示固定 f0 时沿 ab 写入 | `LAYOUT["steps"]`、intermediate-write 路径 |
| 第二步固定 ab，沿 f0 并行读取 | 中间网格右侧的金色列接入第二个灰框。橙色角格标出所示读列与写行的交点 | `buffer()` 的 intermediate 分支、intermediate-read 路径 |
| (ab\|f0) → (ab\|cd) 的输出分区 | 红箭头落到输出矩阵的粉色列。上、左括号分别标示 ab 与 cd | output-write 路径、output 网格 |
| 正交分区要求发生在两步之间 | 黑箭头从下方说明指向中间网格，明确约束所属的缓冲 | `LAYOUT["note"]`、buffer-requirement 组 |

## 可迁移改造点 / Adaptation Guide

- 在 `LAYOUT["buffers"]` 中设置阶段位置、行列数及维度名。用 `pitch` 改变单元格边长，括号跨度随网格尺寸调整。
- 在 `buffer()` 中按新访问次序设置读列、写行及交点。让每对色条与对应箭头沿用 `PALETTE` 中的配色。
- 在 `LAYOUT["steps"]` 中替换运算式，并在 `routes` 中调整折线路径，使两端分别对齐被访问的色条和运算框。移动中间网格时，同步移动下方说明与黑箭头。

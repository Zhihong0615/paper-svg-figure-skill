# 循环迭代执行时序对照图 · Loop execution schedules

**来源 / Source** — *EagerlyElastic: Correct-by-Construction Eager Execution in Dynamically-Scheduled HLS*, FPGA ’26, Fig. 2, p. 4.

**原图图注 / Caption**

> Figure 2: Execution schedules for Circuit 2A, 2B, and 2C in Fig. 1. Blue arrows show control flow dependencies, orange arrows show the loop output, and red lines indicate discarded results. As shown, eager execution can multiply throughput.

**复现指标 / Fidelity** — 963 × 788 px，ink_iou = 0.9704，mae = 1.23（每通道 0–255）。

## 适用原文场景 / When to Use

当论文将吞吐量提升归因于循环迭代可以更早启动时，使用共用周期轴的分组时序图。读者可以逐行对照下一次迭代何时开始、依赖哪次条件判断，以及循环退出后哪些提前计算的结果需要丢弃。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | draw.py 实现 |
|---|---|---|
| 2A 等待分支条件后才重新进入循环 | 迭代分别从周期 1、5、9 开始。绿色条件判断框跨 4 个周期，白色自增框跨 1 个周期 | SCHEDULES 中的 starts 与 operation() 的 cycles |
| 2B 提前进入一次，2C 提前进入两次 | 2B 前两行在相邻周期启动，2C 前三行在连续周期启动。左栏吞吐量由 0.25 增至 0.5、0.75 | starts 控制横向错位，rate 给出各组数值 |
| 分支条件仍约束后续迭代 | 沿带圆点的蓝色折线，从后续迭代的位置回看其依赖的条件框 | dependencies 中的行索引对 |
| 循环输出以及需要丢弃的结果 | 橙色右箭头对齐输出行的自增框，红色横线分别划过每个作废行的两个操作 | output 选择输出行，discard 选择作废行 |

## 可迁移改造点 / Adaptation Guide

- 在 SCHEDULES 中为每种电路设置 starts（从零计的启动周期）和 offsets（纵向行距倍数）。同步调整 numbers、number_x 与 label，定位迭代编号、电路名和吞吐量。
- 按新的控制关系填写 dependencies、output、discard。三者均使用从零计的行索引，discard 的第二项控制上方删除线向左伸出的距离。
- 用 LAYOUT 的 cycle 与 half_lane 统一调整周期宽度和操作框高度。在 circuit() 的两次 operation() 调用中修改操作名和持续周期。时间轴长度改变时，同时更新 grid() 的刻度数及右边界。
- PALETTE 和 FONTS 集中控制语义色与字号，以便同一论文中的多张时序图保持一致。

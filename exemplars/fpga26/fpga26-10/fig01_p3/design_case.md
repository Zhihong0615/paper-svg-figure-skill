# 双向条件交换图 · FSM–datapath condition exchange

**论文来源 / Source**　*HACE: HLS-Tool-Agnostic CDFG Extraction from RTL Designs*，FPGA ’26，图 1。

**原图图注 / Caption**

> Figure 1: Datapath and FSM abstraction in the RTL netlist. The only information exchanged between them is conditions (“Cdata” and “Cfsm”). The purpose of HACE is to identify these structures in any HLS-produced RTL netlist and exploit them to reverse-engineer the originating program’s control-dataflow graph (CDFG).

**复现指标 / Fidelity**　541 × 424 px，ink_iou = 0.9222，mae = 1.64。

## 适用原文场景 / When to Use

当段落同时讨论“某个运算在哪个状态执行”和“哪项运算结果决定下一状态”时，可将状态图与数据通路并列。本文用这一构图解释 HACE 为何需要从 RTL 网表中识别两类子图及其间的条件信号，才能重建原程序的控制数据流图。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| HLS 调度生成集中式 FSM | 左框内的蓝色 S1–S4 圆节点和黑色有向边表示状态及转移。 | `STATES`, `TRANSITIONS` |
| 多个 DFG 合并为数据通路 | 右框汇集绿色运算节点，黑色箭头表示数据流向。 | `OPERATORS`, `DATA_EDGES` |
| 状态条件使能寄存器或选择数据路由 | 红色 Cfsm 虚线从状态指向运算，标明执行该运算所需的控制条件。 | `CONDITIONS` 中的 Cfsm 路径 |
| 数据通路计算的条件决定状态转移 | 红色 Cdata 虚线折返至 FSM，显示状态更新对数据的依赖。 | `CONDITIONS` 中的 Cdata 路径 |
| 数据通路与数据端口、存储器端口连通 | 上下方箭头标记数据输入和输出，右侧一对反向箭头表示存储器接口。 | `DATA_EDGES` 与 `port-and-subsystem-labels` 分组 |

## 可迁移改造点 / Adaptation Guide

1. 在 `STATES` 和 `OPERATORS` 中调整节点，再更新 `TRANSITIONS`、`DATA_EDGES` 的端点。每条路径的最后一点即箭头端。
2. 在 `CONDITIONS` 中按“条件名、从生成方到使用方的折线坐标、标签位置”填写跨区信号。保留箭头方向以区分执行使能与状态反馈。
3. 在 `LAYOUT` 中调整画布、边界和节点半径，在 `build()` 中移动对应的端口标签和延伸点线。`PALETTE` 和 `FONTS` 统一控制色彩与字体。

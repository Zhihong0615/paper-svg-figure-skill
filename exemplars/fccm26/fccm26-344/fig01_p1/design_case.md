# 从执行树到任务流 · Execution tree to task stream

**来源**　*NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*，FCCM 2026，图 1。

**Caption**

> Fig. 1: Example task-parallel execution. Task-level parallelism transforms a control-dominated graph into streaming tasks. We show the process from the example control graph at the top. (a) Accelerator initialization with root. (b) Processing element (PE) 0 generates tasks 1 and 2 to local queue. (c) PE 0 executes task 1; the scheduler moves task 2 into PE 1’s queue, and then PE 1 executes task 2. (d) Queues accumulate ready tasks for the PEs to execute as a continuous stream.

**复现指标**　960 × 1055 px，ink_iou = 0.9663，mae = 1.44。

## 适用原文场景 · When to Use

当论文需要说明控制密集型程序如何在运行时产生并行性，可以选取一个父任务和两个子任务，让读者先看清生成关系，再沿队列追踪两个子任务如何落到不同的处理单元。末帧将这个具体例子推广到持续供给就绪任务的情形。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 运行时展开的执行树 | 圆节点表示任务，箭头从父任务指向子任务，宽椭圆概括后续子树 | `NODES`、`BRANCHES`、`tree()` |
| (a) 根任务初始化 | 红色 T0 从队列 0 经 Execute 虚线指向 PE 0，同色同名连接树节点和执行状态 | `PALETTE`、`CARDS["a"]` |
| (b) PE 0 生成子任务 | Spawn 实线从 PE 0 指回本地队列，绿色 T2 和蓝色 T1 并列入队 | `CARDS["b"]`、`actions()` |
| (c) 本地执行与跨队列窃取 | 蓝色 T1 由 PE 0 执行，绿色 T2 经 Steal 虚线进入队列 1，再由 PE 1 执行 | `CARDS["c"]`、`actions()` |
| (d) 持续的就绪任务流 | 两个队列各用一排灰蓝条块表示就绪任务，每个 PE 上用通用标签 T 表示当前任务 | `panel()`、`CARDS["d"]` |

## 可迁移改造点 · Adaptation Guide

- **更换任务图**　编辑 `NODES` 中的任务名和坐标、`BRANCHES` 中的父子关系，以及 `tree()` 中通向后续子树的边。同一任务在树、队列和 PE 中沿用同一组 `PALETTE` 色值。
- **更换调度过程**　用 `PANELS` 设置各快照的队列与 PE 位置，用 `CARDS` 指定每一步可见的任务，再在 `actions()` 中调整箭头起终点、曲线控制点和动作标签。
- **调整尺寸与队列深度**　用 `LAYOUT` 修改画布、框体和任务块尺寸，用 `FONTS` 调整字体。修改 `panel()` 中的条块数量和 `stream_pitch`，即可改变末帧显示的任务数量与间距。

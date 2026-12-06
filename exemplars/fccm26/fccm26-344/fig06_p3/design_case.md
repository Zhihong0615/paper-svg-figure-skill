# 局部环网调度器与队列溢出路径 · Local-ring scheduler with queue spill and refill

**论文来源 / Source**　*NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*, FCCM 2026, Fig. 6.

**原图图注 / Caption**

> Fig. 6: HardCilk scheduler. This figure is a zoomed-in version of the scheduler in Figure 5. The scheduler load balances tasks through a local ring network. The scheduler server extends hardware queue capacity by spilling tasks to off-chip FPGA memory and refilling the queues when utilization drops.

**复现指标 / Fidelity**　995 × 542 px · ink_iou = 0.9837 · mae = 1.62.

## 适用原文场景 / When to Use

当原文需要解释「每个处理单元都有本地队列，系统如何平衡负载并处理队列溢出」时，可采用这种局部架构图。上方重复的两行展示每个 PE 的取任务与访存路径，底部单列队列溢出和回填路径。本文以该单 FPGA 结构为基准，随后在图 8 中引入远程任务服务器。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应绘图结构 |
|---|---|---|
| 放大图 5 中的调度器 | 淡绿色区域包住本地网络、队列和服务器，PE 与内存位于其外 | `scheduler` 组及 `PALETTE["scheduler"]` |
| 通过本地环网窃取任务、平衡负载 | 三个 Task Unit 纵向排列；向上的箭头和左侧回线构成有向环 | `local-network`、`local-ring` |
| 每个 PE 通过自己的硬件队列创建或获取任务 | Task Unit、Task Queue 和 Task PE 同行对齐，双向箭头表示交换 | `units`、`queues`、`pes` 及 `arrow(..., both=True)` |
| PE 访问任务数据 | 两条 Access task data 连线汇入右侧同一内存矩形 | `task-transfers`、`memory-hierarchy` |
| 片上队列溢出时写入主存，利用率下降时回填 | Scheduler Server 直接连接内存，双箭头表达转存与回填 | `scheduler-server` 及底部 Offloading tasks from BRAM 连线 |

## 可迁移改造点 / Adaptation Guide

- **增减 PE**　同步调整 `LAYOUT` 中的 `units`、`queues`、`pes`、`row_baselines` 和 `link_y`。保留一行 Task Unit 对接服务器，并在 `draw()` 中调整访存注释的坐标。
- **改换拓扑**　通过 `ring_x`、`ring_left`、`ring_top`、`ring_bottom` 移动回线。若连接方向发生变化，修改传给 `arrow()` 的端点顺序或 `both` 参数。
- **替换存储层次或模块名称**　在 `draw()` 中编辑 `block()` 和 `label()` 的文字，根据标签宽度调整矩形边界及文字中心。使用 `PALETTE`、`FONTS` 和 `LAYOUT["border"]` 统一配色、字号和线宽。

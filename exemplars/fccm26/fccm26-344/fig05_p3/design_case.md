# 按任务类型分层的 FPGA 硬件架构图 / Task-specific FPGA architecture

**Paper** — *NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*, FCCM 2026, Fig. 5.

**Original caption**

> Fig. 5: HardCilk instantiation for the Fibonacci example (Figure 4). Each task type uses a dedicated scheduler for task load balancing. fib tasks obtain empty sum closures from the sum closure allocator and both task types return arguments via the sum argument notifier. This work redesigns the schedulers and argument notifiers for multi-chip task parallelism.

**复现指标 / Fidelity** — 980 × 543 px，ink_iou = 0.9643，mae = 2.16。

## 适用原文场景 / When to Use

当段落从硬件模板转向具体算法实例，需要解释「谁调度任务、谁执行任务、结果如何使后续任务就绪」时，可使用此图式。Fibonacci 实例中的一条依赖链尤其适合这样表达：fib PE 从分配器取得空 sum 闭包地址，两类 PE 向通知器返回参数地址，通知器将就绪的 sum 任务送回调度器。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念 | 视觉编码 | draw.py 对应结构 |
|---|---|---|
| 每种任务有独立的负载均衡调度器 | 左侧两个同尺寸绿框，加粗 sum、fib，与各自的 PE 水平连接 | `scheduler-sum`、`scheduler-fib` |
| 模板接入用户以 HLS 或 RTL 编写的 PE | 中部以错位叠框表示同类型 PE，用任务名标识各组 | `pe-sum`、`pe-fib` 的 `stack` 类型 |
| 两类 PE 返回参数，就绪 sum 任务重新进入调度 | 两条向上箭头汇入蓝色通知器，一条向左箭头指回 sum 调度器 | `return-sum`、`return-fib`、`ready-sum` |
| fib 任务取得空 sum 闭包 | 分配器位于 fib PE 下方，边标签明确标出传递的是预分配地址 | `allocator`、`allocate`、`fetch-address` |
| 调度器借助片外存储扩展队列容量 | 上下两条跨图双向箭头连接调度器和右侧存储层次框，与中部 PE 的数据访问线分开 | `offload-sum`、`offload-fib`、`memory` |

## 可迁移改造点 / Adaptation Guide

- 在 `MODULES` 中按新算法增减调度器、PE 组和共享模块，设置边框位置和文字基线。用星号包围任务名可在同一行混排粗体和常规文字。
- 在 `LINKS` 中按生产者和消费者设置起止坐标、单双向标志及边标签；移动模块时同步移动相连端点。
- 用 `LAYOUT` 调整画布、叠框偏移和箭头尺寸，用 `PALETTE` 和 `FONTS` 统一修改模块配色与字号。

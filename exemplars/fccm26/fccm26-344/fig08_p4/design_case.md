# 双 FPGA 远程调度架构图 · Remote task server topology

**来源 / Source**　*NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*，FCCM 2026，Fig. 8。

**Caption**　“Fig. 8: Remote task server. It connects the schedulers of HardCilk, load balancing tasks among connected FPGAs. It uses information from the local scheduler server to decide task movement direction. When the local scheduler has a surplus of tasks, the server listens for task requests. Conversely, when local queues are near depletion, it gets tasks from remote schedulers.”

**复刻指标 / Fidelity**　1951 × 683 px，ink_iou = 0.9776，mae = 1.99。

## 适用原文场景 / When to Use

当论文介绍如何将单 FPGA 调度器扩展到跨设备负载均衡时，用并排的同构节点交代新增模块的位置。读者可从 Scheduler Server 沿红箭头找到控制信号，再沿彩色通路追踪任务如何进出本地网络。队列富余时响应请求、接近耗尽时向远端取任务，这两种行为共用同一套硬件。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| Connected FPGAs | n、m 两个设备框重复相同的计算与调度结构 | 用 `LAYOUT["panels"]` 实例化 `draw_panel` |
| Single-FPGA scheduler | 浅绿色调度区内，本地任务单元以黑色双向箭头连接队列或调度服务器 | `unit_rows`、`queue_rows` 与 `arrow(..., both=True)` |
| Additional unit on the scheduler network | 深绿色带将额外的 Task Unit 与粗框 Remote Task Server 放在同一区域，蓝、黄箭头标出相反方向 | `remote_band`、`remote_server`、`local_in`、`local_out` |
| Steal/serve signal | 红色折线由 Scheduler Server 指向 Remote Task Server，旁标 Steal / Serve | `draw_panel` 中的 `control` 路径 |
| AXI4 Stream ports connecting to the network | Ethernet Star Network 横跨两台设备，绿箭头从网络进入服务器，紫箭头返回网络 | `ethernet` 边框与 `receive`、`send` 路径 |

## 可迁移改造点 / Adaptation Guide

- **设备数量**　编辑 `LAYOUT["panels"]` 的设备名和平移量，并相应调整 `canvas` 与 `ethernet` 的跨度。
- **本地并行度**　成对修改 `queue_rows`、`pe_rows`，同步调整 `unit_rows`、各行文字基线和连接端点。
- **调度机制**　按新架构移动 `remote_server`，修改 `draw_panel` 中的控制标签与折线路径。通过 `PALETTE` 更新通路颜色，用 `FONTS` 调整字号与行距。

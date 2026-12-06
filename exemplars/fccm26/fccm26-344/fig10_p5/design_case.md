# 架构图原型 · 本地通路中的远程地址分流器

**Source** *NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*, FCCM 2026, Fig. 10, p. 5.

**Original caption** “Fig. 10: Remote notifier server, dark blue region, inside the HardCilk argument notifier.”

**Replica metrics** 916 × 554 px · ink_iou = 0.9758 · mae = 1.30（RGB，0–255）

## 适用原文场景 (When to Use)

当论文描述“在已有硬件通路中插入一个模块，按地址归属决定本地处理或远程转发”时，可用此图同时交代插入位置和两个去向。本文中的远程通知服务器把 join counter 的地址送回分配该地址的 FPGA。读者可以从左侧沿通知链追踪本地路径，再从中央服务器向下追踪跨 FPGA 路径。

## 原文语义 → 视觉元素映射表 (Text-to-Visual Mapping)

| 原文概念 | 视觉编码 | draw.py 中的控制项 |
|---|---|---|
| 将远程通知服务器集成到 HardCilk 参数通知器 | 浅蓝底容纳三个组件，深蓝底单独标出新增服务器 | `LAYOUT["notifier"]`、`LAYOUT["highlight"]` |
| 在通知网络和原服务器之间过滤地址 | 三个模块从左到右排列，红色箭头将地址送入中央模块 | `NODES` 的前三项、`incoming-address` |
| 本地 closure 的地址继续传给本地服务器 | 金色箭头从中央模块向右进入 Argument Notifier Server | `local-delivery` |
| 属于其他 FPGA 的地址转发至对应节点 | 紫色下行箭头接入底部 Ethernet Star Network，绿色上行箭头表示接收方向 | `remote-send`、`remote-receive`、`ethernet` |
| 图中区分参数地址与参数值的路径 | 两个 Task PE 向上发送地址，水平双向箭头连接右侧存储层次 | `upper-address`、`lower-address`、`upper-value`、`lower-value` |

## 可迁移改造点 (Adaptation Guide)

- 修改 `NODES` 中的边界、名称和文字基线，替换处理单元或服务器。调整 `LAYOUT` 的浅蓝区域以覆盖整个子系统，再让深蓝区域对准新增模块。
- 在 `LINKS` 中为每条通路指定端点、颜色键和双向标志。移动模块后同步更新端点，使箭头落在相应的模块边缘。
- 用 `PALETTE` 调整各路径的颜色，用 `FONTS` 统一字号。修改 `build()` 中的 `annotations` 标签，写明新通路实际承载的地址或数据。

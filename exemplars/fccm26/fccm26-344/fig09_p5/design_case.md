# 状态驱动的请求与任务路由图 · Remote task server architecture

**论文**　*NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*，FCCM 2026，图 9。[Paper context](paper_context.md)

**原图注**

> Fig. 9: Remote task server architecture. The Steal/Serve signal informs the FSM of the local scheduler status. When starving locally, the FSM drives the request generator to send a request to the inter-FPGA network. Demux routes arriving tasks to the local scheduler. When tasks are locally abundant, the control FSM listens for incoming requests. If a request is received, the FSM informs the local network reader to read and send tasks to the requesting FPGA.

**复刻结果**　894 × 589 px，ink_iou = 0.9281，mae = 1.75。

## 适用原文场景 · When to Use

当论文段落说明「同一入口接收多类消息，由本地状态决定其去向」时，可用这种结构图。读者可从左侧入口沿箭头追踪单条消息，也可从上方的状态信号追踪控制决策。本例中，本地任务短缺时主动发出请求，任务充足时则可响应收到的请求。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | draw.py 中的定位 |
|---|---|---|
| AXI4 Stream 同时承载请求和任务 | 绿色入口箭头在黑色圆点分叉，一路向上进入 FSM，一路向右进入 Demux | `junction`、`observe-input`、`receive` |
| 调度器报告状态，任务短缺时生成请求 | 红色 Steal / Serve 箭头进入 FSM，沿 Generate 到 Request Generator，再沿 New Request 到 Arbiter | `scheduler-status`、`generate`、`new-request` |
| 收到请求后可响应或转发 | Select 控制 Demux。响应时，请求终止于 Kill 圆圈；转发时，请求沿水平箭头进入 Arbiter | `select-demux`、`suppress-request`、`forward-request` |
| 将收到的远端任务交给本地调度器 | Demux 下方支路通向 Local Network Writer，蓝色箭头向左送出任务 | `remote-tasks`、`scheduler-in` |
| 取出本地任务以响应请求 | 黄色箭头从左侧进入 Local Network Reader，折线将任务送入 Arbiter，紫色箭头经 Master 发出 | `scheduler-out`、`local-tasks`、`network-out` |

## 可迁移改造点 · Adaptation Guide

- 用 `LAYOUT["boxes"]` 定义处理模块的位置和尺寸，用 `LAYOUT["switches"]` 的顶点定义分流和汇合模块。调整拓扑时同步移动相连端点。
- 在 `ROUTES` 中按消息流向填写起点、转折点和终点。若新系统支持更多请求处理方式，从 Demux 添加分支，并按实际行为连接终点。
- 在 `LABELS` 中设置每行文字、水平中心与基线。外部接口的色值由 `PALETTE` 控制，字体和字号由 `FONTS` 控制。运行 `python3 draw.py` 重新生成 SVG。

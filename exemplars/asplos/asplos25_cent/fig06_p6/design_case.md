# 双向端口与虚拟通道队列 · Bidirectional port with virtual-channel queues

**论文 / Source**　*PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference*，ASPLOS 2025。  
**原图注 / Caption**　“Figure 6. CXL Port Architecture.”  
**复刻指标 / Fidelity**　862 × 577 px，ink_iou = 0.9206，mae = 2.55（RGB 色阶 0–255）。

## 适用原文场景 / When to use

当段落既要定义通信端点，又要解释报文如何按方向和类型进入虚拟通道时，可用此图式。本文第 5 页以当前设备为 Local，将对端分为 Host 和 Remote。读者从上向下沿右列追踪入站请求，从下向上沿左列追踪出站响应，并可在同一高度比较两侧队列。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码 | 对应源码 |
|---|---|---|
| Host、Remote 是对端，Local 是当前设备 | 顶部共享对端框与底部本地框，加粗 H、R、L 使端点名称与队列缩写对应 | `BLOCKS`、`label()` |
| CXL port 包含收发逻辑及虚拟通道 | 中央深蓝矩形围住端口内部模块，两端设备位于框外 | `LAYOUT["frame"]` |
| 主机及远端的请求经 Rx 解包后进入 H2L、R2L 队列 | 右列自 Rx 向下经过 Flit Unpack，分流至四个并排队列。框内两行分别给出方向和报文类型 | `BLOCKS["unpack"]`、`LANES["receive"]` |
| 返回主机及远端的响应分配至 L2H、L2R 队列 | 左列四个队列接收 Prepare Request 的输出，向上汇入 Flit Pack，再经 Tx 返回对端 | `LANES["transmit"]`、`BLOCKS["pack"]` |
| 原图中的跨列处理关系 | Integrity Check 向左连接 Prepare Request，向下连接本地侧 Request | `build()` 中的连接端点、`arrow()` |

## 可迁移改造点 / Adaptation guide

- 替换端点或处理阶段时，在 `BLOCKS` 中修改名称、矩形边界与文字基线，并在 `build()` 中调整对应连线端点。
- 改变虚拟通道配置时，在 `LANES` 中逐项设置左右边界、方向码与类型码。新增方向或类型后，核对出线位置，尤其是原图中偏左接出的 R2L/RWD。
- 改变画布和笔画规格可调整 `LAYOUT` 与 `PALETTE`。字体由 `FONTS` 定义。替换标签后可移除其 `TYPE_SETTINGS` 条目，恢复默认居中排版。

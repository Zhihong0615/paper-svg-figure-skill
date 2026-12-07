# 架构对照与数据通路放大图 · Architecture comparison with a data-path inset

**论文**　*NELSSA: A GPU-PNM Heterogeneous System for Mixed-Length LLM Serving via Length-based Request Placement*，MICRO 2026，第 5 页。  
**图注**　“Fig. 4. Overall architecture of NELSSA.”  
**复刻指标**　961 × 1213 px，ink_iou = 0.9802，mae = 3.57。

## 适用原文场景 · When to use

当论文先指出已有架构的容量瓶颈，再提出新的工作负载放置策略，并需要交代该策略如何落到硬件上时，可采用这种三联图。NELSSA 从已有的 prefill–decode 分离出发，将长上下文注意力交给高容量 PNM 层。读者先对照节点分工，再沿编号追踪一次查询怎样送达 PNM、怎样返回 GPU。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文概念 | 图中编码 | Python 实现 |
|---|---|---|
| 已有系统已分离 prefill 与 decode | (a) 用两组灰色节点建立基线。每张前卡含四个 GPU。 | `overview()`、`node()` |
| 按长度放置请求，缓解 decode 注意力容量瓶颈 | (b) 在右侧增加桃色 PNM 节点。“Short Attention / FFN” 与 “Long Attention” 分别对齐两个计算层。 | `overview()`、`PALETTE` |
| GPU 与 PNM 紧密交互 | 虚线将 (b) 的异构节点连接到 (c)。步骤 1–2 沿下行箭头传递查询和簇 ID，步骤 4–5 沿上行箭头返回部分和最终输出。 | `architecture()`、`arrow()`、`badge()` |
| PNM 硬件中的注意力计算 | 步骤 3 将点积、Softmax、A–V 乘加排成纵向流水线。右侧并列内存控制器和 DDR5，以带簇编号的网格表示 KV 缓存。 | `module()`、`STAGES`、`cache()` |

## 可迁移改造点 · Adaptation guide

- **替换拓扑**　在 `overview()` 中调整 `node()` 的层叠边界、设备行列和标签位置。保留两幅图中共有节点的对齐关系，让新增硬件容易辨认。
- **替换数据通路**　在 `architecture()` 中调整主机、互连和消息标签，同时更新箭头方向与步骤编号。按目标硬件修改 `STAGES`、级间箭头及 `cache()` 的行宽和簇标签。
- **统一版式**　用 `PALETTE` 和 `FONTS` 更换角色配色及字体。用 `LAYOUT` 调整画布、总线边界、描边宽度及流水线间距。

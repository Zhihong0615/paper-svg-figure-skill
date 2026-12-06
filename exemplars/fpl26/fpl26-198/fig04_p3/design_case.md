# 主机—FPGA 流程与计算核展开图 · Host–FPGA workflow with kernel detail

**Paper** — *DGNNFlow: A Streaming Dataflow Architecture for Real-Time Edge-based Dynamic GNN Inference in HL-LHC Trigger Systems*, FPL 2026, Fig. 4, p. 3.

**Caption** — “Fig. 4. DGNNFlow Architecture for Real-time Edge-based Dynamic GNN Inference”

**Replica verification** — 2134 × 651 px · `ink_iou = 0.9859` · `mae = 2.44`

## 适用原文场景 · When to Use

当段落同时描述主机如何准备输入，以及加速器如何并行消费输入时，可用左侧流程交代调用顺序，再从计算节点引出右侧内部结构。本例中，源节点嵌入由多个 bank 并行读取，目标节点嵌入经中间缓冲广播。两条路径在同一组 MP 单元会合，适合用横向数据通路和纵向扇出表达。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文或图注中的概念 | 图中的编码 | Python 实现 |
|---|---|---|
| Host 准备权重、节点嵌入和动态构图产生的边列表 | 绿色主机域与深蓝色 FPGA 域分列，箭头将输入连到对应加载步骤 | `background()`, `workflow()` |
| 每个 GNN 层的计算 | 从 GNN Compute 引出两条虚线，展开圆角框内的逐层数据流 | `workflow()`, `LAYOUT['detail']` |
| BRAM 输入缓冲划分为 Pedge 个 bank，供 MP 单元并行读取 | 四行 bank 与四个 Enhanced MP Unit 对齐，逐行连接 | `bank()`, `LAYOUT['row_centres']` |
| 复制嵌入到 Intermediate NE Buffer，再经 FIFO 广播目标节点嵌入 | 底部缓冲向左接入 Broadcast，四条向上的 FIFO 通路分别到达四个 MP 单元 | `detail()`, `fifo()`, `route()` |
| MP 单元经 streaming FIFO 将消息送往适配器 | 每行 MP 输出经过一组空心方格，汇入跨四行的金色 MP-to-NT Adapter | `fifo()`, `surface()` |
| 输入、输出 NE 缓冲按 GNN 层交替使用 | 对称的 bank 堆栈上方以双端向下的虚线标出交替关系 | `bank()`, `detail()` |

## 可迁移改造点 · Adaptation Guide

- **替换算子流程**。修改 `workflow()` 中的任务名称、文字基线和连线端点。保留放大框与被展开算子的对应关系。
- **改变并行度**。用 `LAYOUT['row_centres']` 指定通道中心，并同步调整 `bank()` 的容器高度、`detail()` 的广播分支索引和 NT 输出通路。方格表示 FIFO，格数无需解释为实际队列深度。
- **调整版面与样式**。用 `LAYOUT` 中的横坐标移动主要模块，在 `detail()` 中同步更新相连折线的端点。`PALETTE`、`GRADIENTS` 和 `FONTS` 分别控制取样色、模块渐变和字体。

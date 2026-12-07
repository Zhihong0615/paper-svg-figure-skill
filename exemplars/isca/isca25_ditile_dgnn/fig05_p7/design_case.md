# 层级放大的加速器微架构图 · Accelerator microarchitecture at four scales

**来源**　《DiTile-DGNN: An Efficient Accelerator for Distributed Dynamic Graph Neural Network Inference》，ISCA 2025，Figure 5。

**原图图注**　“Figure 5: (a) The overview of DiTile-DGNN accelerator, (b) the reconfigurable and distributed tile array, (c) the microarchitecture of the proposed tile, (d) the microarchitecture of the proposed PE.”

**复刻验证**　2154 × 683 px，ink IoU **0.9704**，MAE **4.36**（0–255 RGB），91.34% 的像素在各通道 ±15 的误差范围内。

## 适用原文场景 · When to use

当论文先解释工作量如何估算、分配和执行，再用阵列拓扑、片内通信和计算单元说明硬件如何实现这些策略时，可采用此图式。读者在 (a) 沿编号跟踪一次请求，然后沿虚线依次进入阵列、单个 tile 和单个 PE。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中的具体表达 | 绘图入口 |
|---|---|---|
| Host 提交请求，控制单元分派模型信息和图元数据 | (a) 左侧接口连至 Request Dispatcher，珊瑚色箭头分支至两个子模块，圈号标出顺序 | `overview()`、`arrow()`、`badge()` |
| 按顶点估算负载，联合选择快照和顶点并行度 | (a) 并列放置 Vertex Workload 表与并行因子表，两条向上箭头汇入工作量生成器 | `workload-computation`、`parallelization-strategy` 组 |
| 为不同 tile 生成均衡的动态工作量 | (a) Reservoir 与生成器共享虚线外框，输出表将 tile 编号与 BDW 配对 | `workload-generator` 组 |
| 水平环处理跨快照的时间依赖和复用，垂直 Re-Link 支持不规则的空间通信 | (b) 4 × 4 绿色 tile、红色路由器 R 与黑色环路呈现重复拓扑，紫色旁路和白色开关标出可重构连接 | `tile_array()` |
| 每个 tile 集成路由接口、复用 FIFO、分布式缓存和 4 × 4 个 PE | (c) 将接口、FIFO 和缓存置于矩阵左侧，放大连线指明阵列中被展开的 tile | `tile_detail()`、`detail-callouts` 组 |
| 图注进一步展开单个 PE | (d) 由本地缓存和数据分派器向下读至乘法阵列、带加法器的缓存组，再顺着箭头读到 PPU 的四项操作 | `pe_detail()` |

## 可迁移改造点 · Adaptation guide

- **换工作流**　编辑 `overview()` 的表格数据、模块名、编号和箭头折点。并行计算的步骤可沿用左右并列的布局。
- **换互连拓扑**　修改 `LAYOUT` 的 `tile_x/y`、`routers_x/y`，同步调整 `tile_array()` 中各行回线高度、各列纵线位置和边界开关。单个 tile 内的 PE 布局由 `pe_x/y` 与 `tile_detail()` 控制。
- **换计算内核**　在 `pe_detail()` 中替换运算符、缓存组和 PPU 操作。移动面板后，同步更新 `detail-callouts` 的虚线端点，使放大来源仍然明确。
- **换视觉规范**　`PALETTE` 管理模块与连线颜色，`FONTS` 提供基础字体。`TYPE_RUNS` 保存原标签的字体与字距校准值，新标签可直接通过 `label()` 指定字号和宽度。

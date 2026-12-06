# 主机与 FPGA 的流式计算架构 · Host–FPGA streaming architecture

**来源 / Source**　FPGA ’26，*SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry*。原图注为 “Figure 3: SORCERI streaming architecture diagram.”

**复现指标 / Fidelity**　1038 × 733 px，ink_iou = 0.9664，mae = 2.14。

## 适用原文场景 / When to Use

当论文需要解释“一组主机输入如何在加速器上经过多个阶段，最后返回一个结果”时，可采用这种架构图。SORCERI 的段落同时讨论了 kernel 间的流式连接和不同 quartet 类别的计算需求。读者可以沿箭头追踪一次计算，也可以从叠层边界看出哪些阶段随并行度一起复制。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | 对应绘图结构 |
|---|---|---|
| 主机输入 basis set 与 quartet indices | 输入框用绿、蓝两色标记数据类型，HBM 到 Start 的两条箭头呼应这两种颜色 | `host-io`、`high-bandwidth-memory`、`PALETTE` |
| 数据经 PCIe 在主机与 FPGA 之间传输 | 黄色横带划分执行域，左侧箭头向上送入数据，右侧红箭头向下返回结果 | `system-domains`、`host-io` |
| 各阶段实现为 Vitis HLS kernel，阶段间通过 stream 连接 | 白色圆角框承载阶段名，黑色箭头给出顺序，包括从 Vertical RRs 向左进入 Gaussian Quadrature 的折返 | `STAGES`、`kernel-streams` |
| Primitive ERI 计算的并行度 | 浅红底板向右上错位叠放，Dispatch 分发，多个输出汇入 Contraction，括注标明 Parallelism Factor | `primitive-eri-engines`、`parallel-streams`、`parallelism-annotation` |
| 输出 contracted ERIs | Contraction、Horizontal RRs、Store 从左至右排列，Store 的输出箭头与主机结果标签同为红色 | `STAGES`、`host-io`、`PALETTE['result']` |

文中将 21 个常用 canonical quartet 类别划分到三个 overlay。图中叠层由 *Parallelism Factor* 标注，表达计算副本。自由运行流水线和 PIPO 缓冲属于阶段内部实现，图画到 kernel 粒度。

## 可迁移改造点 / Adaptation Guide

- **替换算法**时，编辑 `STAGES` 中的名称、框尺寸和标签基线，再调整 `kernel-streams` 内各条 `arrow()` 的途经点。最后一个点决定箭头尖端的位置。
- **改变并行范围**时，通过 `LAYOUT['panel']` 设置共享底板，通过 `copies`、`offset` 设置层数和间距，同步调整分发线、汇合线及括注。
- **替换平台或数据类型**时，编辑 `LAYOUT` 中的 FPGA、HBM、PCIe 与主机边界，并同步更新 `host-io` 标签和 `PALETTE` 数据颜色。`FONTS` 控制字体和两级主要字号。

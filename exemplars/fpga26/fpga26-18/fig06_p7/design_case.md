# 全连接与分级循环移位 / Fully connected vs. multistage rotation

**论文来源 / Source**　*SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry*，FPGA 2026，图 6，第 7 页。

**原始图注 / Caption**　“Figure 6: Element rotation scheme with lower congestion and resource utilization.”

**复制度 / Fidelity**　1013 × 897 px，ink_iou = 0.9480，mae = 1.90。

## 适用原文场景 / When to Use

当论文声称分级互连能在保持端到端可达性的同时降低扇出和多路选择器规模时，可用此图同时解释两件事。上排比较实现一次元素旋转所需的全部候选连线，下排追踪同一个输入元素，说明分级结构如何让它到达任一输出位置。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中的编码 | draw.py 实现 |
|---|---|---|
| 读取缓冲区时旋转元素 | A、B 各有八个等宽方格，列位置标识元素槽位 | `register()`、`LAYOUT["lanes"]` |
| 全连接基线 | 左上每个输入直连八个输出，共 64 条有向边 | `network()` 中遍历全部偏移量 |
| 渐进式多级移位 | 右上加入 T0、T1。三级依次允许保持位置或移动 4、2、1 个槽位，越界时绕回 | `SHIFT_STEPS`、`(i+s)%n` |
| 降低扇出和选择器规模 | 两栏保持相同槽位数。右栏每级每个节点仅有两个候选去向，每个目的节点也仅需从两个来源中选择 | `shifts = (0, SHIFT_STEPS[stage])` |
| 第一个输入仍可到达所有输出 | 下排用粗黑箭头标出首元素的候选路径，其余连线为灰色。右栏可达位置数从 1 增至 2、4、8 | `reachable`、`arrow()`、`PALETTE["inactive"]` |

## 可迁移改造点 / Adaptation Guide

- 调整位宽时，修改 `LAYOUT["lanes"]` 和 `SHIFT_STEPS`。例如 16 个槽位可采用 (8, 4, 2, 1)，并在 `staged_y` 中设置五行位置。原文实现采用方形缓冲区，各维长度为 2 的幂。
- 更换示踪元素时，修改 `network()` 中 `reachable` 的初始索引，并同步调整 `CAPTIONS`。改变移位方向时，修改目的槽位的模运算。
- 调整版式时，联动修改 `LAYOUT` 中的单元尺寸、列起点、行位置和画布，以及 `main()` 中的标题与图注锚点。用 `FONTS` 和 `PALETTE` 统一字体与颜色。

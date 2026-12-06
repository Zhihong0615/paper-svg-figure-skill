# 统一数据通路与四项局部优化 / Unified datapath with four optimization panels

**论文来源**　*ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA*, FCCM 2026, Fig. 4, p. 4.

> Figure 4: Unified linear engine design with LUT pre-computation. Key optimizations include: ➊streaming tiling strategy, ➋memory-efficient weight reordering, ➌LUT-based non-linear activations, and ➍precision-preserving pre-shifting.

**复刻指标**　2056 × 763 px，ink_iou **0.9552**，mae **3.70**。93.27% 的像素在各 RGB 通道上的绝对误差均不超过 15。

## 适用原文场景 / When to Use

当论文先给出一条可复用的计算流水线，再分别解释算术、访存和精度优化时，可采用此构图。读者沿左侧五个阶段追踪一个 tile，借助虚线放大框查看硬件实现，然后按编号阅读各项优化。每个编号回答一个具体问题，例如权重怎样连续读取，或在哪一步丢失小数精度。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中如何表达 | 绘制入口 |
|---|---|---|
| 流式动态量化与统一线性引擎 | 输入、权重和缩放 tile 位于五级流水线上方；下箭头标明从量化到融合后处理的顺序 | `pipeline` |
| 4-bit APoT 将乘法转为移位、查表和求和 | 紫色放大框展开 LUT 预计算；控制包经 FIFO 送入绿色框中的并行 PE、符号反转器和加法树 | `precomputation`、`compute_lanes` |
| ➊ 用固定 tile 适配不同层形状 | 橙色双向箭头标出 1 与 T；配色将激活向量、权重块和各块的 scale 对应到下方累加式 | `tiling` |
| ➋ 离线重排权重以支持连续突发读取 | 同一批灰度块在两种布局中保持身份；读序箭头和红色虚框标出重排后的一组连续数据 | `reordering` |
| ➌ 用 LUT 保存相对 ReLU 的对称差值 | 上下两图分别画 SiLU 和 Softplus；十字采样点仅覆盖差值曲线的非负输入侧 | `activations` |
| ➍ 将预左移融合到 LUT 生成中 | 以 43 × 0.25 为例，对照直接右移与先扩大 F 位再移位的位串；虚线标出位边界，斜纹标出移出的位 | `preshift` |

## 可迁移改造点 / Adaptation Guide

- 更换量化格式时，在 `preshift` 中同步修改位串与截断位置，在 `labels_preshift` 中更新等式和结果。`LAYOUT["bit"]` 控制位格间距。
- 更换阵列时，调整 `tiling` 的 `tiles` 区域列表、`LAYOUT["tile"]` 和 `compute_lanes` 的通道布局。维度箭头与下方分块算式需要随矩阵形状一起调整。
- 更换激活函数时，替换 `activations` 中的解析式、标签和采样范围，并核对差值的方向与对称性。原图分别使用 ReLU − SiLU 和 Softplus − ReLU。
- 更换版式时，修改 `LAYOUT`、`PALETTE`、`FONTS` 与相应的 `labels_*` 函数。新标签可省略 `advance` 并传入目标宽度，由 `label` 统一排版。

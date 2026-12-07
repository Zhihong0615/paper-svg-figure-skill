# 融合算子、稀疏映射与硬件架构 | Fused and sparse accelerator design space

**论文来源 / Source**　*FSGen: Agile Fused and Sparse Accelerator Generator with Accurate Power Model for LLM Applications*, DAC 2026, Figure 1, p. 2.

**原图图注 / Caption**　“Figure 1: Our proposed design space and generator covering (a) fused operations, (b) sparsity, and (c) architecture.”

**复刻指标 / Fidelity**　973 × 616 px · ink_iou = 0.9762 · mae = 4.24（RGB 通道，0–255）。

## 适用原文场景 / When to Use

当段落需要同时解释“哪些算子可以融合”“哪些计算可以跳过”“这些计算由什么硬件执行”时，可用三栏并置这三个层次。FSGen 以 attention 和 softmax 说明融合后中间张量可直接传给后续 PE 阵列，从而减少访存。左栏保留分支与汇合，让读者沿连线识别张量依赖。中栏用具体索引展示稀疏判定，右栏给出承载这些计算的硬件结构。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| Fused attention 与 fused softmax | 两组圆角算子框分别用浅桃色、浅黄色。连线表示中间结果传递，保留分支直达末端算子的路径 | `OPERATIONS`、`EDGES`、`operations()` |
| Compute-centric algorithm | 灰框内逐级缩进 i、j、k 循环，用颜色区分循环、条件与输出张量 | `dataflow()`、`formula()` |
| 虚拟分块与时空映射 θ | 蓝、紫、绿底色分别标出计算索引、PE 坐标和时间，下方四个 PE 展示候选位置 | `virtual-and-sparsity-tilings` 组、`pe()` |
| 稀疏谓词 Φ 与物理分块 | 两行索引对照，桃色强调谓词。红色 O 对应 skip，绿色勾对应 valid。下方保留两个有效 PE | `physical-tiling-and-spacetime` 组、`check()` |
| Architecture design | 纵向排列 DMA 与控制器、分成多个 bank 的 L1、互连方式及 3 × 3 PE 阵列。嵌套边框区分模块与内部单元 | `architecture()`、`node()`、`pe()` |

## 可迁移改造点 / Adaptation Guide

- **替换工作负载**　在 `OPERATIONS` 修改算子名称与边界，再调整 `EDGES` 端点，使每条边对应新计算图中的张量依赖。
- **替换稀疏规则**　在 `dataflow()` 同步修改循环、θ 映射、Φ 谓词及 PE 状态。公式长度改变时，随之调整彩色底框宽度。
- **替换硬件配置**　在 `architecture()` 的 `modules` 与行列循环中修改模块、bank 数、网络名称及阵列尺寸。`LAYOUT` 控制画布、分栏线与 PE 尺寸，`PALETTE` 和 `FONTS` 统一颜色与字体。

# 双输入汇合的编译流水线 · Dual-input compiler pipeline

**论文**　*PolyCIM: Improving Data Reuse in Digital CIM Accelerators with Polyhedral-Based Compilation*，ICCAD 2026。  
**原图注**　“Figure 2: Overview of the PolyCIM framework.”  
**复现结果**　1035 × 832 px，ink_iou = **0.9467**，mae = **3.44**（RGB 通道取值 0–255）。

## 适用原文场景 · When to use

当段落同时回答“编译器读取什么”“软件与硬件如何共享表示”“哪个变换使数据复用成为可能”时，可采用此构图。上半部并列两种输入，中间用一行记号交代共同表示，下半部把最大空间留给变换前后的迭代点。读者可以沿两处高亮的点理解斜向复用如何转为与计算轴对齐的复用。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文概念 | 视觉编码 | 对应源码 |
|---|---|---|
| DNN 算子的嵌套循环定义迭代空间 | 左上控制流图局部放大成三级缩进的循环体 | `workload()`，`loop-nest` 组 |
| CIM 单元包含多个 macro，并受寄存器和存储层次约束 | 右上叠放单元，正面横排四个 macro，两侧放寄存器，下方列出两级存储 | `hardware()` |
| 算子与硬件使用统一的多面体表示 | 两个输入箭头汇入同一横栏，用域 𝒟 与访问关系 𝒜 表示共同接口 | `LAYOUT["abstraction"]`，`down()` |
| 数据复用暴露使斜向复用与轴对齐 | 前后点阵保留相同投影视角，红色斜框与绿色横框突出复用方向的改变 | `lattice()`，`stage()` |
| 计算映射需满足寄存器广播与 macro 阵列约束 | 点阵右侧用寄存器列和单元格矩阵表示映射目的地 | `mapping()` |
| 数据移动优化完成后输出映射与调度 | 第三阶段的折线箭头引至底部卷轴与输出名称 | `pipeline()`，`schedule` 组 |

## 可迁移改造点 · Adaptation guide

- 替换输入时，分别修改 `workload()` 的循环层数与 `hardware()` 的单元堆叠、macro 数量和存储标签。`LAYOUT` 控制各区边界，内部图元采用画布坐标，调整分区后应同步调整内容位置。
- 换成其他循环变换时，修改 `lattice()` 的前后两层颜色表、网格间距、投影偏移和高亮框。两幅图保留相同的观察方向，便于比较复用关系。
- 替换目标硬件时，按新架构修改 `mapping()` 的寄存器列和阵列单元格。阶段文字与箭头在 `pipeline()` 中，输出名称在 `main()` 中。全图颜色与字体由 `PALETTE` 和 `FONTS` 管理。

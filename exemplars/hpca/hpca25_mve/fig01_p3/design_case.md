# 从 L2 缓存到位线外设 | Cache-to-bitline architectural zoom

**论文**　*Multi-Dimensional Vector ISA Extension for Mobile In-Cache Computing*, HPCA 2025，图 1。复刻沿用参考 PNG 的裁切范围。

**原图图注**（取自上下文中第 3 页的完整引文）

> Fig. 1. (a) Mobile core with in-cache computing enabled for half of the L2 cache. (b) In-SRAM computing activates two word-lines of an SRAM array using an extra row decoder. (c) Bit-Serial (blue), Bit-Hybrid, and Bit-Parallel (blue + orange) modifications to the bitline peripheral.

**复刻指标**　1044 × 742 px，ink IoU **0.9734**，RGB MAE **3.46**，逐像素各通道误差均 ≤ 15 的比例为 **94.70%**。

## 适用原文场景 | When to use

当段落从“现有硬件的哪一部分承担新功能”讲到“单次操作怎样执行”，最后比较几种实现所需的额外电路时，可用逐级放大图。本例从一半 L2 容量的用途变化切入，用阵列行列说明操作数如何对齐，再放大一条位线的外设，解释 256 条位线为何可以构成 256 个并行通道。

## 原文语义 → 视觉元素映射表 | Text-to-visual mapping

| 论文概念 | 图中编码 | Python 绘制入口 |
|---|---|---|
| 半数 L2 用于缓存内计算 | 两叠同尺寸 SRAM 表示容量分区，计算侧底部的浅绿条和加号标出改动位置 | `cache()`、`sram_stack()` 的 `active` 参数 |
| 两个输入沿位线对齐，两条字线同时激活 | 绿色 A 与紫色 B 单元共用列线；左侧并列两个行译码器，红色行标为 A + B | `sram_array()`、`LABELS["array"]` |
| 每条位线上的位串行运算 | 虚线从阵列底部的窄条引至单个位线外设。沿 BL、BLB 可追踪感测放大器、蓝色逻辑门以及 Sum、Carry | `zoom_guides()`、`bitline_peripheral()` |
| BP 与 BH 需要位线间通信，BH 在段内传递进位 | 橙色选择器和带下标的 Cout、Shift 信号区分相邻位线。C 触发器保留段间加法所需的进位 | `inter-bitline-carry`、`inter-bitline-shift` 分组及 `LABELS["peripheral"]` |

## 可迁移改造点 | Adaptation guide

- **替换架构**时，先改 `core()` 和 `cache()` 中的模块与连线，再用 `LAYOUT` 和 `zoom_guides()` 对齐放大框及其来源。
- **替换阵列操作**时，同步调整 `sram_array()` 的列线、单元中心与行定义，以及对应括号和行标签。保留同列对齐即可继续表达通道并行关系。
- **比较新电路方案**时，在 `bitline_peripheral()` 内修改对应门、选择器和信号线，以 `PALETTE` 统一模块与端口的类别颜色。文字、基线和下标在 `LABELS` 中编辑，新标签默认采用 `FONTS` 的自然字距。

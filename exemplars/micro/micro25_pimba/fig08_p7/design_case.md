# 双 Bank 交错访问与四级流水线 · Interleaved-bank pipeline

**论文**　*Pimba: A Processing-in-Memory Acceleration for Post-Transformer Large Language Model Serving*, MICRO 2025，图 8，第 7 页。

**图注**　“Pimba accelerator architecture leveraging access interleaving.” 本卡按论文标题恢复了提取文本中乱码的加速器名称。

**复刻指标**　975 × 624 px，ink IoU **0.9797**，MAE **3.60**（RGB 通道范围 0–255）。

## 适用原文场景 · When to Use

当论文声称“两组存储体共享一个计算单元，仍能每轮启动一次计算”时，需要同时解释硬件如何连接，以及读写如何错开。此例中，沿迭代 *i+2* 的列向下读，Stage 1 从上方 bank 取 U1，Stage 4 同时写回下方 bank 的 B0。再向右看一列，两个 bank 的读写角色互换。这个局部时序解释了论文所述的吞吐量为何可以保持。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中如何读 | Python 生成位置 |
|---|---|---|
| 两个 bank 共享一个 SPU | 上下两块 DRAM 网格经蓝、绿行缓冲区接入同一 SPE。选择器和带箭头的回路给出数据方向。 | `spu()`、`dram()`、`bank_buffer()` |
| 读取旧状态，衰减与外积并行 | 虚线将 SPE 放大到中栏。沿 Read 向下，寄存器的输出分至同一高度的两个 MX Multiplier。 | `spe()` 中的 `dataflow`、`mx-left`、`mx-right` |
| 相加得到新状态，点积与写回同时进行 | 两条乘法支路汇入 MX Adder。下方寄存器的输出分至 Dot Product Unit 和 Write。 | `mx-adder`、`dot-product` 及写回支路 |
| 跨迭代交替访问 | U、B 与蓝、绿分别对应两个 bank。数字区分同一 bank 的不同计算。沿右下对角线追踪同一标签，可见它逐级推进。 | `SCHEDULE`、`PALETTE`、`pipeline()` |

## 可迁移改造点 · Adaptation Guide

- **更换调度。** 先按“行 = 阶段、列 = 迭代”填写 `SCHEDULE`。用 `None` 表示空槽，同步修改 `LAYOUT["columns"]`、`LAYOUT["stage_y"]`、阶段分隔线和迭代刻度。
- **更换硬件。** 在 `spu()` 修改 bank 和选择器连接，在 `spe()` 修改运算块、寄存器及箭头端点。将并行运算放在同一高度，让寄存器边界对齐右栏阶段。
- **沿用颜色语义。** 在 `PALETTE` 同时更新行缓冲区与调度格的配色。保留格内字母与序号，方便读者在灰度印刷时追踪同一计算。

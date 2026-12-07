# 调用协议改写前后的并排伪代码 · Paired instruction listings

**论文**　*DECA: A Near-Core LLM Decompression Accelerator Grounded on a 3D Roofline Model*，MICRO 2025。左栏为 Figure 8 的基线序列，右栏为 Figure 9 的 TEPL 序列。Figure 9 的图注为 “CPU pseudocode for TEPL-based DECA invocation. The architectural tile registers TReg1 and TReg2 get renamed to different physical tile registers in each iteration.”

**复刻结果**　886 × 428 px，ink_iou = 0.8865，mae = 1.96。

## 适用原文场景 · When to use

当论文声称一种新指令简化了调用协议，且读者需要核对每轮执行哪些操作、哪条依赖仍然存在时，可以并排展示同一段循环的两个版本。本例右栏第 4 行将结果写入 TReg₁，第 5 行随即读取它。跨轮重复相同的架构寄存器名，则要结合图注中的物理寄存器重命名来解读。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文语义 | 视觉编码 | Python 实现 |
|---|---|---|
| 基线写入元数据后，用 fence 防止关联 load 越过这次写入 | 左栏红色 ST 和 Fence 在相邻行出现，黑色 TLoad、TComp 显示后续操作 | 左侧 LISTINGS，PALETTE 中的 store |
| TEPL 方案每轮只需两条指令 | 右栏蓝色 TEPL 与黑色 TComp 成对重复，以中间第 4、5 行表示第 i 轮 | 右侧 LISTINGS，token() |
| 读者需要区分前一轮、本轮和后一轮的元数据 | M 的下标依次写为 i−1、i、i+1，省略点延续循环 | subscript() 与 dots 行 |
| TComp 消费同一轮的 TEPL 结果 | 前一行赋值箭头左边的 TReg₁ 在下一行右边再次出现，TReg₂ 接收计算结果 | listing() 的目标、源操作数，assignment() |

## 可迁移改造点 · Adaptation guide

- 在 LISTINGS 中按程序顺序填写操作码、目标下标和源下标。引入新指令时，同步修改 listing() 中的操作数规则。
- 修改 LAYOUT 的栏起点、行距、字符步长、画布尺寸与横线范围，以容纳新序列。两栏独立编号，便于正文逐行引用。
- 在 PALETTE 中指定需要比较的指令颜色。CODE_SHAPES 复用原论文的矢量字形，新增字符默认采用 FONTS 中的等宽字体。行号与下标保留为 SVG 文本。

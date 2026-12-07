# 可配置硬件数据通路 · Configurable hardware datapath

**来源 / Source**　*Configurable DSP-Based CAM Architecture for Data-Intensive Applications on FPGAs*, DAC 2025, p. 3.  
**原图注 / Caption**　“Fig. 2: DSP-based CAM cell.”  
**复现指标 / Fidelity**　1048 × 375 px，ink_iou = 0.9020，mae = 2.00。

## 适用原文场景 / When to Use

当论文解释如何配置已有的硬件单元来实现新功能时，可将配置值标在其作用的位置，让读者沿数据通路核对运算过程。本例中，A 与 B 拼接成 48 位操作数，与同宽的 C 进行 XOR，再经带掩码的比较产生 CAM 匹配结果。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念 | 图中编码 | 对应实现 |
|---|---|---|
| 一个 DSP48E2 slice | 圆角外框包围内部资源，输入和输出箭头跨越边界 | `slice-boundary` |
| 两个 48 位操作数 | 三行寄存器按 B、A、C 排列，总线斜线旁标出 18、30、48。A、B 汇合处用实心节点，上支路标为 A:B | `PORTS`、`register_bank()`、`register-routing` |
| OPMODE 选择操作数 | 下方配置值指向梯形选择器，两路 48 位总线进入 ALU | `selector()`、`mode-controls` |
| ALUMODE 配置逻辑运算 | 上方控制箭头将具体位串关联到 ALU 圆形节点，正文说明其执行 XOR | `mode-controls`、`logic-unit` |
| 匹配判定 | 运算结果从左侧进入等号节点，48 位 MASK 从下方进入，右侧输出 PATTERNDETECT 和 True / False | `masked-comparison`、`pattern-detect-output` |

## 可迁移改造点 / Adaptation Guide

- **替换接口**时，编辑 `PORTS` 中的名称、位宽和行位置。若拼接关系变化，同步调整 `draw()` 中的寄存器连线、选择器支路标签及 `selector()` 中的位宽标注。
- **替换运算**时，修改 `mode-controls` 的配置位串、`operation()` 的节点标签和输出信号名称，使控制箭头指向实际受控部件。
- **调整版式**时，用 `LAYOUT` 设置画布、外框、寄存器尺寸、运算节点及箭头大小。配色和基础字形分别由 `PALETTE` 与 `FONTS` 控制。

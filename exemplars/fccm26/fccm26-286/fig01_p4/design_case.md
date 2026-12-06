# 带双层验证的编译工具链图 · Compiler workflow with two verification levels

**论文出处 / Source**　*HGQ-LUT: Fast LUT-Aware Training and Efficient Architectures for DNN Inference*，FCCM 2026，图 1，第 4 页。

> Figure 1. The overall workflow of the HGQ-LUT framework, with the LUT- layer natively supported in both HGQ and da4ml.

**复现指标 / Fidelity**　1067 × 530 px，ink_iou = 0.9830，mae = 3.76（RGB 通道，0–255）。

## 适用原文场景 / When to Use

当一段方法描述同时交代“哪些层能共同训练”“模型如何变成硬件代码”“在哪一级检查行为”时，可用此图式。沿蓝色主箭头能读出从 HGQ 训练到 da4ml 生成硬件的顺序；沿指向同一仿真框的两条支路，则能定位 DAIS 与 RTL 两个逐位验证入口。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文中的概念或图示细节 | 视觉编码 | 对应 SVG 组 |
|---|---|---|
| LUT-Dense、LUT-Conv 可与其他算术层统一训练 | 淡黄色训练框并列容纳 LUT-Layers 和其他层，弯箭头接入基于伪量化的快速仿真 | `model-training`、`fast-emulation` |
| 已训练模型交给 da4ml，将操作转换为 DAIS | 粉色追踪框接收模型，向下进入 IR。右侧回转箭头表示 operation retracing | `symbolic-tracer`、`da4ml-ir`、`ir-to-trace` |
| 图中展开 IR 的组成 | 金色 SSA 子框列出操作字段及 I/O 元数据，并列的绿色子框列出 L-LUT 定义 | `ssa-form`、`operation-schema`、`io-config`、`lut-definitions` |
| 生成 Verilog 或 VHDL 供硬件综合 | 深灰流水线与重定时框向左连到输出框，源码与构建脚本各占一格 | `pipelining`、`output` |
| DAIS 可直接解释执行，RTL 需经 GHDL 或 Verilator 编译仿真 | IR 向左、输出向上汇入同一浅青框，两行标签给出各自的执行方式 | `ir-to-emulator`、`rtl-to-emulator`、`bit-exact-emulation` |

## 可迁移改造点 / Adaptation Guide

- 通过 `LAYOUT` 调整画布和阶段框的位置、尺寸、圆角。阶段移动后，同步调整 `build()` 内的子框、`LABELS` 内的坐标和 `draw_arrows()` 内对应的连接端点。
- 换用新论文的 IR 时，在 `build()` 中增删操作字段或查找表定义，用 `group()` 保持字段与所属结构一同编辑。
- 在 `LABELS` 中替换文案。新文案可省略 `Label.origins`，使用字体的自然字距。`FONTS` 控制字体与字重，`PALETTE` 控制各阶段和箭头的颜色。

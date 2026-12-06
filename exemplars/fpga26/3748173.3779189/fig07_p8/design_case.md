# 位域打包与双速率 DSP 数据通路 | Packed-operand DSP datapath

**来源 / Source**　Jindong Li et al., *Hummingbird+: Advancing FPGA-based LLM Deployment from Research Prototype to Edge Product*, FPGA 2026, Fig. 7, p. 8. DOI 10.1145/3748173.3779189.

**原图注 / Caption**　“Figure 7: Optimizations of floating point multiplier.”

**复现指标 / Fidelity**　984 × 504 px，ink_iou = 0.9770，mae = 4.37。

## 适用原文场景 / When to Use

当论文用“两个乘积如何共用一个 DSP”解释资源节省时，可把端口位域、操作数选择和时钟速率放在同一张图中。本文将两组 FP16 乘法的尾数乘法与指数加法打包，并用双速率时钟复用 DSP。正文报告相较 IP 实现，DSP 用量减半。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 读者在图中看到什么 | Python 入口 |
|---|---|---|
| 两组乘积 xw、yz | 打包区顶部并列两个乘法式，下一行起按实际端口展开 | `packing()` |
| FP16 存储 10 位尾数，乘法使用扩展后的 11 位尾数 | 格式标题给出存储位宽。A、D 字符串分别将常数 1 与 x、y 的十位尾数拼接，紫、蓝底色区分两组字段 | `PACKING` |
| 输入选择和校正需要附加逻辑 | 右侧三组选择器分别产生 wzmant、wzexp 和 crt；这些名字在 B、C 端口再次出现。灰字标出各支路的 LUT 数 | `SELECTORS`、`selector()` |
| 通过 INMODE 控制 DSP 输入，复用乘加资源 | 左下方列出 A、D、B、C 和 INMODE 引脚；DSP 输出侧标出尾数积与指数和各自占用的位段 | `datapath()` |
| 两个速率域完成运算和归一化 | DSP 块内写 clk x2，归一化块内写 clk x1。右侧汇入符号、指数和尾数结果并输出 FP16 | `LAYOUT`、`datapath()` |

## 可迁移改造点 / Adaptation Guide

- **换精度或打包方案**　同步修改格式标题、`PACKING` 中的拼接式与色块起止坐标，再检查输出 P 的位段标注。
- **换选择逻辑**　调整 `SELECTORS` 的输入、输出和位置，并在 `selector()` 更新支路的 LUT 数、反相器和寄存器。让支路输出与打包表采用相同的信号名。
- **换器件或时钟比**　在 `datapath()` 修改器件名、引脚和时钟标注。用 `LAYOUT` 调整面板与模块尺寸，用 `PALETTE` 统一字段配色。

# 双平台吞吐率可行域 / Throughput feasibility frontiers

**Source** · *Design Rules for Extreme-Edge Scientific Computing on AI Engines*, FPL 2026, Fig. 1.

**Original caption**

> Fig. 1. Our design rules for AIE allow larger NN implementations to meet and surpass the 40 MHz throughput requirement of the LHC trigger system [21], [22]. While PL is sufficient for small NNs such as Jet-tagger [23] and τ Event Selection [24], larger NNs such as VAE [25], Qubit Readout [26] and the Deep Autoencoder [21] can only meet the performance requirement on AIEs using our design rules.

**Replica fidelity** · 853 × 778 px · ink_iou **0.9567** · mae **3.53**. 折线节点与模型横坐标由图像反推，用于复现图形。

## 适用原文场景 / When to Use

当段落讨论“模型增大后，哪种平台还能达到固定吞吐率”时，可以把平台上限、系统要求和实际工作负载放在同一坐标系中。本文中，PL 资源趋于饱和后需要提高算术单元的复用率，吞吐率随之下降。沿 40 MHz 水平线从左向右读，可见前两个模型落在 PL 可行域内，后三个模型落在采用论文设计规则的 AIE 所扩展的区域内。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 参数或函数 |
|---|---|---|
| 每次推理的计算量 | 对数横轴表示总 MAC 数，每翻倍前进相同距离 | `MACS`, `X()` |
| 每秒可完成的推理数 | 线性纵轴，以百万次推理/秒（MHz）计 | `Y()`, `LAYOUT["ymax"]` |
| PL 与 AIE 的吞吐率上限 | 边界折线下方为可行域；蓝色覆盖共有区域，露出的粉色表示 AIE 扩展的范围 | `FRONTIERS`, `envelopes()` |
| LHC 触发系统的实时要求 | 红色水平虚线与 40 MHz 注释 | `TRIGGER`, `reference()` |
| 五个模型在相同要求下的可行性 | 空心方块的横坐标给出模型规模，纵坐标固定在需求线上；颜色对应左下图例 | `WORKLOADS`, `square()`, `legends()` |

## 可迁移改造点 / Adaptation Guide

1. 以新实验的计算量采样点替换 `MACS`，在 `FRONTIERS` 中填入对应的平台吞吐率。若两条边界相交，调整 `envelopes()` 的填充顺序或使用透明叠色，以区分交叉后的可行区域。
2. 用新系统的需求更新 `TRIGGER`，在 `WORKLOADS` 中替换模型名称、MAC 数和颜色键，并相应更新 `reference()` 的注释及 `legends()` 的图例标题。
3. 用 `LAYOUT`、`FONTS` 和 `PALETTE` 调整画幅、图例位置、字体与颜色；采样范围或计量单位变化时，同步修改 `axes()` 的标题、刻度与格式。

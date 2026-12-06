# 参数敏感性曲线与累积优化分解 / Sensitivity curves and cumulative latency breakdown

**论文来源 / Source** · *SkipOPU: An FPGA-based Overlay Processor for Large Language Models with Dynamically Allocated Computation*, FPL26，图 10，第 23 页。

**原图图注 / Caption**

> Fig. 10. Comprehensive performance evaluation of SkipOPU.(a) Sensitivity analysis to the skipping ratio on SkipOPU and GPU. (b) End-to-end speedup breakdown

**复刻结果 / Fidelity** · 1822 × 610 px，ink_iou = 0.9331，mae = 1.68。

## 适用原文场景 / When to Use

当系统评估段落同时讨论“改变一个运行参数时，两个平台的性能如何变化”和“依次启用优化后，端到端时延降在哪里”时，可将两个问题并排呈现。本例左图显示跳过比例达到 50% 时，SkipOPU 与 GPU 的加速比分别为 1.93× 和 1.16×。右图逐步加入优化，用柱内两个阶段的变化解释总时延的下降。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | draw.py 对应结构 |
|---|---|---|
| Dynamic skipping ratio | 横轴按实际百分比间距布点，保留 0% 的共同起点 | RATIOS、LAYOUT |
| Normalized system speedup | 纵坐标编码加速比，点旁标注倍数。蓝色上三角代表 SkipOPU，绿色下三角代表 GPU | SERIES、sensitivity、marker |
| Cumulative optimization stages | 从左到右排列七根共用基线的柱，每根柱顶表示该配置的总时延；红字给出相对最终配置的归一化倍数 | STAGES、breakdown |
| Prefill 与 Decode | 淡蓝底段与浅黄上段的高度分别编码两阶段的时延，段内黑字给出各阶段相对初始配置的加速比 | STAGES、PALETTE |
| 相邻配置新增的优化 | 柱间斜体文字标出 DSP packing、dynamic skipping 等步骤，虚线箭头连接相应阶段的数值 | TRANSITIONS |

## 可迁移改造点 / Adaptation Guide

- 更换敏感性实验时，修改 RATIOS 与 SERIES 中对应的观测值及标签偏移。复刻图的坐标按点位测量，标签保留两位小数。用 LAYOUT 中的 x_per_percent 和 y_per_unit 设置比例尺。
- 更换优化序列时，在 STAGES 中更新各柱顶与分界线的纵坐标、倍率和文字基线。柱高应从同一单位的时延换算。若输入为加速比，先用各阶段基准时延除以对应加速比，再堆叠。
- 在 TRANSITIONS 中更新相邻配置的新增操作与箭头高度。调整阶段数时，同步调整 LAYOUT 中的柱间距，以及 breakdown 中的基线长度和图例位置。
- PALETTE 控制两条曲线及两个阶段的颜色，FONTS 控制图内与页眉字体。各面板、数据系列、优化步骤与图例均有独立 SVG 分组，可单独编辑。

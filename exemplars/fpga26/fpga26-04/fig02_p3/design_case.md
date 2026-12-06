# 网格上的 B 样条激活函数分解 · B-spline activation decomposition

**来源 / Source**　*KANELÉ: Kolmogorov-Arnold Networks for Efficient LUT-based Evaluation*，FPGA ’26，Figure 2。

**图注 / Caption**　A KAN activation φ(x) represented as a linear combination of B-spline basis functions Bᵢ(x) on a grid over [a,b]: φ(x) = ∑ᵢ₌₁⁵ cᵢBᵢ(x)。上下文文件中的末尾公式残缺，此处按原图补全。

**复刻指标 / Fidelity**　780 × 482 px，ink_iou = 0.9284，mae = 1.09（0–255 色阶）。

## 适用原文场景 / When to use

当段落介绍 KAN 如何在有限区间上表示可学习的激活函数时，这一图式能将网格上的局部基函数、它们的权重与加权求和得到的整体函数联系起来。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 图面编码 | Python 实现 |
|---|---|---|
| KAN activation φ(x) | 顶部黑色粗曲线与区间两端对齐 | `ACTIVATION`，`spline()` |
| B-spline basis functions Bᵢ(x) | 下方五条相互重叠的弧线各有同色索引标签 | `BASES`，`draw_basis()` |
| Linear combination | 中央公式用索引 i 将系数 cᵢ 配对到 Bᵢ(x) | `draw_formula()` |
| Grid over [a,b] | 粗刻度表示网格，两端虚线将 a、b 对应到上方曲线 | `LAYOUT["ticks"]`，`draw_grid()` |

## 可迁移改造点 / Adaptation guide

- 在 `BASES` 中调整各弧线的颜色键、标签位置和控制点 (x, y, dy/dx)。峰值处的斜率为零。
- 更换区间或网格时，联动调整 `LAYOUT` 的轴线、刻度和 `draw_grid()` 的端点标签与虚线。
- 若有实际基函数和系数，用新数据计算加权和，再更新 `ACTIVATION`。本图的控制点重现论文示意曲线，原图未提供系数值。基函数数量变化时，同步修改 `draw_formula()` 中的求和上限。

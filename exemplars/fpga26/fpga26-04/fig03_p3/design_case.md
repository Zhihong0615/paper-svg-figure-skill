# 共享区间上的层间量化映射 · Layer-wise quantization map

**来源 / Source**　*KANELÉ: Kolmogorov-Arnold Networks for Efficient LUT-based Evaluation*，FPGA 2026，图 3。

**原图图注 / Caption**

> Figure 3: Layer-wise uniform quantization. Here, 2-bit inputs 𝑞𝑙−1(𝑥𝑙) are mapped to 3-bit outputs 𝑞(𝑥𝑙+1) over the fixed range [𝑎,𝑏]. Orange markers indicate quantization levels; the dotted curve is the underlying continuous mapping.

**复刻结果 / Fidelity**　完整页面裁切为 1048 × 1096 px。Ink IoU 为 **0.8902**，MAE 为 **2.19**。

## 适用原文场景 / When to use

当段落介绍相邻两层共享的量化区间，并需要说明有限输入码如何对应输出码时，可用此图。读者从一个输入位置向上找到橙点，再向左读取输出层级。原文还说明尺度参数在训练中学习、推理时固定，这一条件适合在配文中说明。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码 | Python 实现或 SVG 组 |
|---|---|---|
| 相邻层共享区间 [a,b] | 横轴两端标 a、b，纵轴上界也标 b | `domain-labels` 与 `axes` |
| 2-bit 输入 | 纵轴及三条竖直点线给出四个可取输入位置 | `quantization-grid`，`input-notation` |
| 3-bit 输出 | 横轴及七条水平点线表示八个输出层级 | `quantization-grid`，`output-notation` |
| 连续映射 | 紫红色虚线沿三段三次 Bézier 曲线平滑上升 | `CURVE`，`PALETTE["mapping"]` |
| 离散量化对应关系 | 每个输入位置用一个橙色圆点标出对应输出 | `LEVELS`，`LAYOUT["marker_radius"]` |

## 可迁移改造点 / Adaptation guide

- **调整位宽。** 在 `quantization_plot()` 中为每个 n 位坐标轴布置 2ⁿ 个层级，计入起点。同步更新 `quantizer_label()` 的位宽和下标，以及 `LEVELS` 中的输入输出配对。
- **替换曲线。** 在 `CURVE` 中设置起点，随后每组三点依次定义两个控制点和一个终点。用新量化器的离散输出确定橙点的纵坐标。
- **更换版式。** `PALETTE` 和 `FONTS` 控制配色与字体。独立插图可复用 `quantization_plot()`，以 `LAYOUT["plot_box"]` 设置裁切范围。`page_text()` 单独绘制参考页中的公式和剪枝段落。

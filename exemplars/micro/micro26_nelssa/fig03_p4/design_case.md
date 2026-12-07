# 随硬件配置移动的交叉点 · Configuration-dependent latency crossover

**论文来源**　NELSSA: A GPU-PNM Heterogeneous System for Mixed-Length LLM Serving via Length-based Request Placement，MICRO 2026，图 3。

**原图注**　“Fig. 3. Decode attention latency across sequence lengths. A crossover point exists beyond which PNM execution can outperform GPU execution, with its location varying across hardware configuration and system conditions.”

**复刻指标**　1006 × 402 px，ink_iou = 0.9013，mae = 2.30。

## 适用原文场景 · When to Use

当一段论证同时回答“多长的请求值得卸载”和“设备数量怎样改变这个长度”时，可用同一条基准线与多条配置曲线的交点组织图形。本文第 4 页解释，短请求的网络与主机分发开销使 GPU 更快。第 6 页进一步说明，增加 PNM 设备可使更短的请求也从卸载中获益。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 读者从图上看到什么 | Python 对应项 |
|---|---|---|
| 请求长度与解码延迟 | 横轴从 Short 到 Long，纵向位置越低表示延迟越小。两轴表达趋势，未给出数值刻度。 | `axes()` |
| GPU 密集注意力与 PNM 稀疏注意力 | 深红虚线代表 GPU。短序列端的灰色 PNM 曲线均高于虚线，体现卸载的固定开销。 | `curves()`、`PALETTE` |
| 两种执行路径耗时相等 | 黑点标出相交处，竖向虚线把交点与上方方向标记对齐。青色左三角表示较短侧 GPU 更快，橙色右三角表示较长侧 PNM 更快。 | `SERIES` 的交点坐标、`triangle()` |
| 设备数改变卸载阈值 | 沿右侧标签从 2、4 读到 8，灰线逐条降低，对应黑点向左移。 | `SERIES` 的设备数、曲线系数与标签基线 |

## 可迁移改造点 · Adaptation Guide

- 更换硬件配置时，编辑 `SERIES`。每行包含设备数、以归一化横坐标为自变量的三次曲线系数、交点和标签基线。若替换为实测延迟，先在数据坐标中求出与基准线的交点，再映射到画布。
- 更换比较对象时，同步修改 `curves()` 中的基准线、`legend()` 中的名称，以及 `axes()` 中的变量名与单位。方向标记应指向对应执行路径延迟较低的一侧。
- 调整版式时，`LAYOUT` 控制画布、绘图区、图例框及底部箭头，`FONTS` 和 `PALETTE` 控制主要字号与用色。交点和文字采用画布坐标，移动绘图区时需一并调整。

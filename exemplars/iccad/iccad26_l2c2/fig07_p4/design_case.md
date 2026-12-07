# 固定缓存长度下的延迟交叉图 / Latency crossover diagram

**Paper**　L²C²: Enhancing Large-scale Chiplets for Agent Long-Context LLM Inference with Sparse and Distributed Attention，ICCAD 2026。  
**Caption**　“Figure 7: Comm, Comp, and Memory Access latency trends.”  
**Replica**　1003 × 388 px，ink_iou = 0.9544，mae = 3.09。

## 适用原文场景 / When to Use

当一段论文同时讨论“谁随输入增长得更快”和“某项优化在哪个区间有效”时，可在同一组坐标轴上画出各项开销。本文固定缓存长度 P，让每轮新增输入长度 N 变化。新增 token 较少时，Q 传输量小，但每个 token 仍需访问长缓存，因此通信延迟可以低于访存延迟。随着 N 增大，Split-Comm 需要对 Q 分块，其访存优势逐渐消失。图中交点和间距用于表达趋势，坐标轴没有标定数值。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文中的含义 | 图中的编码 | 对应源码 |
|---|---|---|
| 固定 P，观察延迟随 N 的变化 | 所有曲线共享横轴 Input seq_len(N) 和纵轴 Latency | `LAYOUT["plot"]`、`draw_plot()` |
| Q 传输随 N 增长较快，KV 传输受长缓存影响，初始开销较大 | 每个平台各有一陡一缓两条短虚线，红点标记同平台两种传输的交叉位置 | `TRANSFERS`、`draw_plot()` 中的圆点 |
| MCM 的高带宽 NoI 降低通信开销 | 橙、棕色 MCM 曲线低于对应绿色 GPU 曲线，黄色向下箭头标注带宽效应 | `PALETTE`、`noi-bandwidth` 组 |
| Split-Comm 的访存优势随 N 增大而缩小 | 浅蓝实线起初低于深青 Ring 实线，右端汇合；蓝箭头标出小 N 处的差距 | `MEMORY`、`annotations` 组 |
| 计算延迟在大 N 区间增长更快 | 紫色长虚线向上弯曲，图例用单独色带标识计算 | `COMPUTE`、`draw_legend()` |

## 可迁移改造点 / Adaptation Guide

- 换平台或协议时，在 `TRANSFERS` 中改线段起终点。按新的直线交点移动红点，并同步更新 `draw_legend()` 的 `rows` 标签。
- 换算法时，调整 `MEMORY` 的 Bézier 控制点和 `COMPUTE` 的虚线段。用 `down_arrow()` 将箭头移到正文讨论的输入区间。
- 换版式时，先改 `LAYOUT` 中的画布、绘图区与图例边界，再移动以像素定位的标签和注释。`PALETTE` 和 `FONTS` 分别控制配色与字体。运行 `python3 draw.py` 即可重新生成可编辑 SVG。

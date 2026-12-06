# 成本–吞吐量权衡图 / Cost–performance trade-off

**图式**　双系列散点折线图，配等性价比参考线。  
**来源**　*CXL-SpecKV: A Disaggregated FPGA Speculative KV-Cache for Datacenter LLM Serving*，fpga26，§4.4.2，p. 8，Figure 4。  
**Caption**　“Throughput vs. infrastructure cost trade-off. CXL-SpecKV achieves superior cost-performance ratio by reducing need for expensive high-memory GPUs.”  
**复刻验证**　1015 × 758 px，ink_iou = 0.9270，mae = 0.72（RGB 色阶 0–255）。

## 适用原文场景 / When to Use

当论文比较多种系统在不同硬件配置下的成本与吞吐量，并主张某种架构能以更低成本达到给定吞吐量时，采用这一图式。读者可以从同一吞吐量水平横向读出成本差距。例如，在约 3000 tokens/s 处，橙色配置点所需的归一化成本明显低于蓝色曲线对应的成本。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应代码 |
|---|---|---|
| Normalized infrastructure cost | 线性横轴，向右表示归一化基础设施成本增加 | `LABELS["x"]`、`project()` |
| Throughput | 线性纵轴，以 tokens/s 标注单位 | `LABELS["y"]`、`LAYOUT["ymax"]` |
| Different system configurations | 蓝边圆点表示 GPU-Only，橙边方块表示 CXL-SpecKV。每个点代表一个配置，同色虚线连接同系列的配置 | `SERIES`、`marker()`、`draw_plot()` |
| Superior cost-performance ratio | 灰色点线对应恒定的吞吐量／成本比。从原点看，橙色配置点的斜率更大 | `GUIDE_SLOPES`、`project()` |
| Reduced need for expensive high-memory GPUs | 图注解释性价比差异的硬件原因。图中以配置点的位置呈现成本与吞吐量的结果 | `SERIES` 中的成本–吞吐量坐标对 |

## 可迁移改造点 / Adaptation Guide

1. 将新实验的系列名称、标记形状及按成本排序的测量值填入 `SERIES`。本复刻的数值由图中标记中心估读。
2. 用 `LABELS` 更新标题和单位，用 `LAYOUT` 调整坐标范围与刻度间隔。若改变成本的归一化基准，按新单位重设 `GUIDE_SLOPES`，并调整 `draw_plot()` 中参考线的起止成本。
3. 通过 `PALETTE`、`FONTS` 和 `LAYOUT["marker_radius"]` 调整颜色、字体及符号尺寸。新增系列时，为其配置填充色与描边色，并在 `LAYOUT["legend"]` 中为图例留出空间。

# 单板 FPGA 资源利用率 · FPGA resource utilization bar chart

**论文来源**　《FlexViT: A Flexible FPGA-based Accelerator for Edge Vision Transformers》，FPL 2026，第 7 页，图 3。  
**原图图注**　“Fig. 3: FlexViT resource utilization on PYNQ-Z2 board.”  
**复现指标**　978 × 301 px，ink_iou = 0.9687，mae = 2.15（RGB 通道范围 0–255）。

## 适用原文场景 · When to Use

当论文讨论某个加速器映射到一块 FPGA 后，各类硬件资源分别用了多少、哪类资源余量最小时，可用这类柱状图。每根柱都以该板上对应资源的可用总量为分母。读者可以直接看出，FlexViT 的 BRAM 已用约 84%，在四类资源中最接近容量上限。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 论文信息 | 视觉编码 | 对应代码 |
|---|---|---|
| 同一设计 FlexViT，同一目标板 PYNQ-Z2 | 单面板、单系列，四根等宽深蓝柱 | `resource-bars` 组、`PALETTE["bar"]` |
| BRAM 83.9%、LUT 69.3%、DSP 71.8% | 按原图横轴顺序放置资源，柱高表示该类资源的已用比例 | `RESOURCES`、`y_at()` |
| FF 出现在图中，所给正文未列数值 | 第二根柱约为 37.7%，由原图柱高估读 | `RESOURCES` 中的 FF 项 |
| 各类资源受各自容量限制 | 从零起算，共用 0–100% 纵轴，每 25 个百分点设置刻度 | `LAYOUT["maximum"]`、`LAYOUT["step"]`、`grid` 组 |

## 可迁移改造点 · Adaptation Guide

- 将新设计的资源名称和百分比依横轴顺序填入 `RESOURCES`。若报告给出数量，先用已用数量除以目标器件上该类资源的总量，再乘以 100。
- 修改 `AXIS_TITLES` 和 SVG 的 `title` 以匹配论文术语与目标板。用 `LAYOUT` 调整画布、绘图区、柱宽比例和标签位置。
- 通过 `PALETTE` 和 `FONTS` 设置配色与字体。运行 `python3 draw.py` 可重新生成含独立柱形、坐标轴、网格及可编辑文字的 SVG。

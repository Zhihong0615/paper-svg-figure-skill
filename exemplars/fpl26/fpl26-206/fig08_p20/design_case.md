# 双参数负载下的归一化加速比 · Grouped speedup chart

**论文来源**　*SkipOPU: An FPGA-based Overlay Processor for Large Language Models with Dynamically Allocated Computation*，FPL 2026，图 8。

**原图注**　“Fig. 8. Normalized MHA speedup under different dataflow optimization and varying [prefill:decode]”

**复刻指标**　1822 × 640 px，ink_iou = 0.9486，mae = 2.34（RGB 通道值范围 0–255）。

## 适用原文场景 · When to Use

适合呈现同一负载下多种数据流方案相对基线的加速比，以及各方案的收益如何随 prefill 和 decode 配置变化。例如，固定 prefill 为 128 时，蓝柱从 decode 为 1 时的 1.33× 升至 512 时的 1.43×，再降至 1024 时的 1.40×。组内比较回答哪种方案更快，跨组比较回答收益对负载有多敏感。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 论文概念 | 视觉编码 | Python 控制项 |
|---|---|---|
| 成对变化的 prefill 和 decode | 横轴 12 个有序数对，每组固定一对参数 | `ROWS` 前两项与 `axes()` |
| MHA 归一化加速比 | 纵向位置表示倍数，每组红柱统一标注 1× | `LAYOUT["unit_y"]`、`bars()` |
| PartialSkip Attention、KV reuse、KV reuse + OPT | 橙、绿、蓝柱紧邻基线，图例与组内顺序一致 | `SERIES`、`PALETTE` |
| 接近的方案收益 | 柱顶标注原图舍入值，纵轴两侧的断轴符号提示低值区间被省略 | `ROWS` 标签、`frame()` |

## 可迁移改造点 · Adaptation Guide

- 替换 `ROWS` 中的负载数对、柱边界、柱顶和倍数标签。原图标签经过舍入，因此复刻时单独记录了实测柱顶。使用新实验数据时，可按 `unit_y - (speedup - 1) * tick_step / 0.1` 从未舍入的加速比计算柱顶。
- 修改 `SERIES` 中的方案名、图例位置与 `PALETTE` 中对应颜色。每组的柱边界数应比方案数多一。
- 通过 `LAYOUT` 调节绘图区和刻度间距，通过 `FONTS` 设置字体。若新数据需要完整零起点纵轴，应同步调整 `axes()` 的刻度与 `frame()` 的断轴符号。

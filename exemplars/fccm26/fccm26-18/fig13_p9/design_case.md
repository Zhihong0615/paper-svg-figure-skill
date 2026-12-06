# 双指标分组柱状图与几何均值侧栏 · Grouped speedups with geomean panels

**来源 / Source**　《LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs》，FCCM 2026，第 9 页，图 13。

**原图注 / Caption**　“Fig. 13. Speedup of LUT-LLM over InTAR, Allo, and FlightLLM.”

**复现指标 / Fidelity**　958 × 503 px，ink_iou = 0.9483，mae = 2.48。柱高由原图量取，为近似值。

## 适用原文场景 / When to Use

当论文同时讨论多种系统的总体加速比、某个执行阶段的表现，以及这些优势随工作负载的变化时，可采用此布局。本例中，紫柱在六种配置下的解码加速比均约为 6×，端到端加速比则随配置变化。读者可先在左栏逐组比较，再从右上角紫柱与绿柱的比值读出论文所述相对 FlightLLM 约 1.6× 的端到端优势。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应代码 |
|---|---|---|
| 推理配置由输入长度和输出长度共同定义 | 每对长度占一组，上下两行的组中心对齐，下方标注长度对 | `CONFIGS`、`panel()` |
| 四种 FPGA 方案在相同条件下比较 | 每组按蓝、橙、绿、紫排列四根柱，顺序固定；Allo 为 1× 基线 | `METHODS`、`PALETTE`、`SPEEDUPS` |
| 端到端延迟与解码阶段延迟 | 上排显示端到端加速比，下排显示解码加速比；各面板有独立纵轴刻度 | `LAYOUT`、`panel()` |
| 跨配置汇总优势 | 右栏为各方法的几何均值，沿用左栏的颜色与顺序 | `SPEEDUPS` 中两个以 `-mean` 结尾的条目 |

## 可迁移改造点 / Adaptation Guide

1. 更新 `CONFIGS` 与 `SPEEDUPS`。每组数值依照 `METHODS` 排列；新实验可用基准延迟除以各方法延迟得到加速比，再按方法计算几何均值并填入右栏。
2. 替换比较对象时，同步更新 `METHODS`、`PALETTE` 与 `legend()` 的色块位置。当前布局针对每组四种方法；方法数量变化时应相应调整 `panel()` 中的柱宽与居中公式。
3. 按新数据范围调整 `LAYOUT` 中各面板边界、每单位像素数和刻度，并在 `panel()` 中更新轴标题。调整字号用 `FONTS`，检查长配置名和图例是否遮挡柱顶。

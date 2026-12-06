# 双面板分组柱状图 · Paired-metric ablation chart

**Paper** — *ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA*, FCCM 2026, Fig. 9, p. 7.

**Caption** — “Figure 9: Ablation studies on the key components of our activation and weight quantization framework.”

**复现指标** — 881 × 571 px，ink_iou = 0.9511，mae = 4.11。

## 适用原文场景 · When to use

当消融段落讨论移除或替换一个量化组件后，不同规模模型的两项准确率如何变化时，可用同一组配色与横轴顺序逐项对照。例如，观察 ViM-t 的浅蓝柱，从完整方案切换为静态激活量化，Top-1 从 74.2% 降至 69.1%，Top-5 从 92.0% 降至 91.4%。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | Python 入口 |
|---|---|---|
| 移除激活平滑、静态激活量化、逐张量激活量化 | 前三个横轴位置各对应一种设置，长标签分两行 | `CATEGORIES` |
| FP16 Head 与完整方案 Ours | 末两组相邻排列，便于对照同色柱 | `CATEGORIES` 与各面板的 `values` |
| ViM-t、ViM-s、ViM-b | 组内从左至右以浅蓝、青绿、深蓝表示，共享顶部图例 | `SERIES`、`PALETTE`、`legend()` |
| Top-1 与 Top-5 准确率 | 上下分面，纵轴分别为 50–90% 与 60–100%，每格均为 10 个百分点 | `PANELS` 的上下限与刻度步长 |
| 每种配置的准确率 | 柱顶对应读数，柱内白字旋转 90°，保留一位小数 | `panel()`、`label()` |

## 可迁移改造点 · Adaptation guide

- 用新实验条件替换 `CATEGORIES`，按相同顺序填写各面板的 `values`。每行对应一个条件，行内数值按 `SERIES` 排列。
- 用 `PANELS` 设置指标名称、上下限与刻度间隔。若保留截断纵轴，应按刻度比较百分点差。
- 用 `PALETTE` 与 `FONTS` 调整系列色和字体。修改图幅时，同步调整 `LAYOUT`、各面板边界与图例项位置。

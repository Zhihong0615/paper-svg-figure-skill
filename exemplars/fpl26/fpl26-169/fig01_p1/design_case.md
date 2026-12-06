# 设计例：物理封装/芯片堆叠剖面图 (2.5D/3D Hardware Cross-Section Diagram)

- **出处论文**：FPL 2026 (fpl26-169)
- **原图文件**：`target.png`
- **复刻源码**：`draw.py` → `replica.svg`
- **1:1 验收指标**：`ink_iou = 0.9719`，`MAE = 3.52`，`pixel_match(≤30) = 95.17%`

## 1. 原文图注 (Caption)
> Fig. 1: Example of 2.5D and 3D integration in FPGAs.

## 2. 原文核心论述摘录 (Paper Prose)
Advanced packaging technologies integrate multiple smaller, higher-yield dies into a single package: using a passive silicon interposer to connect dies side by side (2.5D integration), or stacking active dies directly atop one another (3D integration).

## 3. 适用场景 (When to Use)
原文对比两种物理结构、封装工艺、芯片堆叠方案（如 2.5D vs 3D、Monolithic vs Chiplet、存算堆叠层结构）时。

## 4. 原文语义 → 视觉元素映射 (Text-to-Visual Mapping)
| 原文要表达的语义 | 对应的视觉设计手法 |
| :--- | :--- |
| 两方案横向对比 | 左右并排 `(a) 2.5D Integration` 与 `(b) 3D Integration`，共享相同配色语汇便于对照 |
| 物理层级材质区分 | 浅粉=FPGA Die、浅蓝=Silicon Interposer、浅绿=Package Substrate、浅黄圆球=C4/μBump/Package Ball |
| 细微结构标注不遮挡主体 | 用细虚线贝塞尔弧形引线箭头把 `C4 Bump`、`μBump`、`Metal Layer`、`Silicon Layer` 引至外侧空白区 |

## 5. 迁移到自己论文的改造指南
修改 `draw.py` 中各堆叠层高度、bump 数量与外侧 callout 标签，可快速画出任何 HBM/Chiplet/3D-IC 物理结构剖面图。

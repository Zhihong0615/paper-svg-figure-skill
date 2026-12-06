# 图像分块到任务输出 · Patch-to-task pipeline

**论文 / Source**　*FlexViT: A Flexible FPGA-based Accelerator for Edge Vision Transformers*，FPL 2026，第 2 页。  
**图注 / Caption**　“Fig. 1: Vision Transformer Architecture.”  
**复现指标 / Fidelity**　930 × 545 px，ink_iou = 0.9933，mae = 1.86（RGB 通道范围 0–255）。

## 适用原文场景 / When to Use

当原文解释二维图像如何成为有序 token 序列，以及哪些操作分别作用于单个 patch 和整个序列时，可采用此图式。读者能沿一列箭头追踪单个 patch，再沿横跨所有列的编码器理解跨 patch 交互。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中的读法 | 对应绘图结构 |
| --- | --- | --- |
| 固定尺寸图像块 | 左下 3 × 3 等大色块按行展开为底部序列 | `GRID`、`SEQUENCE`、`draw_grid()` |
| 线性投影 | 九列 patch 各自向上穿过同一投影横条 | `draw_sequence()`、`LAYOUT["projection"]` |
| 位置编码保留空间顺序 | 投影后的色块标为 1–9，标记各 patch 的序列位置。加法运算在原图中省略 | `draw_sequence()` 中的 `index` |
| 注意力建模块间关系，MLP 进一步提取模式 | 编码器内两条全宽色带由向上箭头相连，先注意力、后 MLP | `draw_encoder()`、`LABELS` |
| 连续通过 N 个编码器层 | 绿色圆角框包住一层的两个模块，右上角 N × 表示重复次数 | `encoder-stack` 组 |
| 编码表示用于分类、检测等任务 | 左向箭头从最后的 MLP 通往粉色 CV Task 框 | `cv-task` 组 |

## 可迁移改造点 / Adaptation Guide

- 改分块方式时，同步修改 `GRID` 的行列与 `SEQUENCE` 的顺序，并用 `LAYOUT` 中的 `cell`、`first_center`、`pitch` 对齐各列。原图序列的第六块与第五块同蓝，而输入网格第六块为深蓝，代码分别保留了两处配色。
- 改编码器结构时，在 `draw_encoder()` 调整层顺序和连接箭头，在 `LAYOUT` 更新色带与外框尺寸。重复次数标注也在该函数中。
- 改任务名称、色彩或字体时，分别编辑 `LABELS`、`PALETTE`、`FONTS`。运行 `python3 draw.py` 重新生成 SVG。

# 带行号的算法清单 · Numbered algorithm listing

**论文来源**　*ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA*，FCCM 2026，图 3。

**原图图注**　“Figure 3: Post-training per-block APoT weight quantization.”

**复现指标**　1130 × 640 px，ink_iou = 0.9977，mae = 3.52。整块浅色底板计入 ink_iou，局部字形差异可在 compare.png 中查看。

## 适用原文场景 · When to use

当方法段提出“分块可将离群权重的影响限制在局部”时，读者需要看清块如何划分，以及哪些权重共享缩放因子。把重排和按块求最大值写成相邻两步，就能从张量形状和归约轴读出这一机制。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中的具体编码 |
| --- | --- |
| 权重、块大小、APoT 候选级别 | 第 1–4 行在函数签名下用紫色说明对应标识符 w、B、Q。 |
| 将离群值的影响限制在局部 | 第 5–8 行先将权重重排为每行 B 个元素，再沿 axis=1 求绝对值的最大值，使每块各有一个 s。 |
| 使用块内尺度归一化 | 第 9–10 行直接写出除以 s 和裁剪到 [−1, 1] 的顺序，绿色注释标出步骤边界。 |
| 将幅值映射到 APoT 级别 | 第 11–16 行先分离符号和幅值，再以 argmin 选出最近的 Q[idx]。蓝色标识算子，黑色保留操作数。 |
| 后续计算所需的量 | 第 17 行以蓝色 return 引出 val、sign、s，可沿行号回查三者的定义。 |

## 可迁移改造点 · Adaptation guide

- 在 `LINES` 中替换函数签名、参数说明与步骤。保留代码缩进，行号由 `draw_listing` 自动生成。
- 在 `TOKENS` 中替换需强调的关键字与函数名。`colored_runs` 识别三引号说明和井号注释，颜色由 `PALETTE` 统一控制。
- 随行数调整 `LAYOUT` 的 `height` 和 `bottom`，随最长行调整 `width` 和 `right`。更换 `FONTS` 时同步校准 `cell`、`code_size` 和 `leading`，保持字符列与行号对齐。

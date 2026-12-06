# 带倍率标注的对数延迟柱图 · Log-scale latency comparison

**论文来源**　*Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration*，FCCM 2026，图 6，第 7 页。

**原图题注**　“Fig. 6. Registration step (TX+MI) latency analysis. The non-optimized PeterPan version presents a 60% overhead, mitigated by the AIE-PL co-design strategy.”

**复刻指标**　1026 × 356 px，ink_iou = 0.9664，mae = 2.85。

## 适用原文场景 · When to Use

当论文比较多个硬件实现完成同一计算步骤所需的时间，而且延迟横跨多个数量级时，可以用对数柱图同时呈现大幅加速和接近持平的结果。本文正好包含这两种比较：PeterPan2 相对最快的 GPU 实现（NVIDIA A5000）加速 21.66 倍，与 TRILLI 则耗时相近。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中如何阅读 | 在 draw.py 中的位置 |
|---|---|---|
| 各实现执行同一个配准步骤 | 横轴标题 Registration Step (TX + MI) 说明共同任务，每根柱代表一个实现 | `BARS`、`title_runs` |
| 配准延迟跨数量级 | 纵轴以秒为单位，主刻度标出 10 的幂；柱顶越低，完成越快 | `LAYOUT["decade"]`、`one_second_y`、对数刻度循环 |
| PeterPan2 对最快 GPU 的优势 | 浅蓝斜纹柱顶的 21.66× 表示 GPU 耗时约为 PeterPan2 的 21.66 倍 | `BARS` 的 `sky` 行、`bar-annotations` 组 |
| TRILLI 与 PeterPan2 延迟接近 | 绿色星纹柱的 1.00× 与末柱的 0.021s 并读，区分相对倍率与绝对时间 | `green` 和 `brick` 行 |
| 区分不同硬件实现 | 填色与斜线、点环、星纹组合区分各柱。给定裁图中未出现图例，前两柱的顶部也已裁去 | `PALETTE`、`texture()`、`plot-window` |

## 可迁移改造点 · Adaptation Guide

1. 在 `BARS` 中按新论文的比较顺序设置颜色、纹理、柱顶和标签。如果输入为秒数 (t)，柱顶坐标可由 `one_second_y - decade * log10(t)` 得到；倍率标签用该实现耗时除以参考实现耗时。
2. 在 `LAYOUT` 中调整画布、柱宽、间距和对数刻度跨度，在 `title_runs` 中替换任务名。原图前两柱使用越过裁剪边界的占位高度，不能据此反推出它们的实测延迟。
3. 修改 `PALETTE`、`FONTS` 和 `texture()` 可沿用新论文的配色与印刷纹理。SVG 的柱、标注、坐标轴和标题均可独立编辑。

# 双面板硬件利用率对照 · Paired utilization panels

**论文来源 / Source**　*I/O Analysis is All You Need: An I/O Analysis for Long-Sequence Attention*，ASPLOS 2026，§6.2.2，第 11 页。

**原图图注 / Caption**　“Figure 12. Utilization comparisons: (a) PE utilization, and (b) EXP unit utilization.”

**复现指标 / Fidelity**　1040 × 313 px，`ink_iou = 0.8925`，`mae = 4.04`。

## 适用原文场景 / When to Use

当段落先比较多种方法对主计算阵列的利用率，再分析其中少数方法对专用单元的利用率时，可为每个单元设置一个面板。两图按相同的工作负载参数分组，各自选择百分比刻度。读者可在组内比较方法，也可追踪同一方法随参数变化的趋势。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念或结论 | 视觉编码 | 对应实现 |
|---|---|---|
| PE 利用率是阵列执行计算的时间占比，图中取各输入序列长度上的几何平均 | 左图每根柱表示一种方法在一个 head dimension 下的汇总结果，每格 30 个百分点 | `PANELS["pe"]` |
| Head dimension 为 64 和 128 | 两面板均按 64、128 从左到右排列，标签位于柱群中心 | `DIMENSIONS`、`centers` |
| AttenIO 的 PE 利用率分别达到 82.1% 和 90.3% | 两组最右侧的黑柱均最高。FLAT、Standard 和 FlashAttention-2 分别用点纹、白底和斜纹区分 | `values`、`series`、`swatch()` |
| 两种方法均使用 online softmax。AttenIO 的 EXP 利用率达 19.9% 和 11.2%，分别为 FlashAttention-2 的 3.3 倍和 2.7 倍 | 右图每组保留斜纹柱与黑柱，每格 5 个百分点。柱高编码绝对百分比，倍数由同组两柱的高度关系体现 | `PANELS["exp"]`、`patterns()` |

## 可迁移改造点 / Adaptation Guide

1. 用新实验条件替换 `DIMENSIONS`。每个面板的 `values` 中，每行对应一个条件，每列按 `series` 顺序填入百分比。此复现的 AttenIO 数值取自正文，其余柱高由原图估读。
2. 用 `base` 设定零线、`unit` 设定每个百分点的像素高度。更改量程时，同步调整 `ticks`、网格位置 `grid_y` 和刻度文字基线 `tick_labels`。
3. 方法数变化时，调整组中心 `centers`、柱距 `pitch`、柱宽 `width` 与图例位置 `legend_x`。在 `swatch()` 中统一方法的填充，使图例与跨面板对照保持一致。画布、字体与颜色分别由 `LAYOUT`、`FONTS` 和 `PALETTE` 控制。

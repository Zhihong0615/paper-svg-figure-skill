# 分组成功率柱状图 · Grouped success-rate chart

**论文出处 / Source**　*The Optimal, The Fast, and The Hybrid: Automatic Placement and Routing for AIE Arrays*，FCCM 2026，图 6。

**原图图注 / Caption**　“Fig. 6. Success rate of different placement algorithms across different benchmark categories.”

**复刻指标 / Fidelity**　1831 × 437 px，ink_iou = 0.9650，mae = 2.20。

## 适用原文场景 / When to Use

当论文既要比较多种算法的总体成功率，又要解释哪些工作负载拉开了差距时，可将分类结果与总体结果并列。本文中 SA + BBCG 成功求解 200/202 个基准，AMD Placer 为 125/202。分组后还能看出，同为 7 个样本的真实应用组中，MILP 从小规模组的 100% 降至大规模组的 14%。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 源码位置 |
|---|---|---|
| 手工放置、AMD 与各自动放置方法 | 每组采用相同的七色顺序，顶部图例标明算法 | `SERIES`、`PALETTE` |
| 合成基准的通信模式、应用规模及样本数 | 横轴按类别分组，标签分行显示名称与 N | `CATEGORIES`、`draw_categories()` |
| 每种方法成功求解的比例 | 柱高共用零基线，斜置整数标注给出百分比 | `yscale()`、`FONTS["value"]` |
| 大规模流水线与大规模真实应用更难求解 | 同类中的柱高差异显示方法受影响的程度，例如 AMD 在两组中分别为 30% 和 57% | `CATEGORIES` 中对应的两行 |
| 全部 202 个基准的总体表现 | 最右侧 Total 柱组给出汇总结果，便于与各子集对照 | `CATEGORIES[-1]` |

## 可迁移改造点 / Adaptation Guide

1. 将新方法的名称、颜色键和图例横坐标写入 `SERIES`，在 `PALETTE` 中设置色值。各组数据按相同方法顺序填写。
2. 在 `CATEGORIES` 中替换类别名称、样本数及成功率。总体百分比应由各组成功数之和除以总样本数，再按图中精度舍入。
3. 调整 `LAYOUT` 中的画布尺寸、组距、柱宽与标注角度，为最长类别名和最高柱的数值留足空间。修改 `FONTS` 可统一调整字号。运行 `python3 draw.py` 生成新 SVG。

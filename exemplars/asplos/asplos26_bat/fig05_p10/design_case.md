# 共用 QPS 标尺的分面分组柱状图 · Faceted grouped bars

**论文**　*Bat: Efficient Generative Recommender Serving with Bipartite Attention*，ASPLOS 2026，第 10 页。  
**图注**　“Figure 5. System QPS Comparison across Datasets for Different Models”  
**复现指标**　1907 × 448 px，ink_iou = 0.9470，mae = 2.64。柱高按原图标尺换算为近似 QPS。

## 适用原文场景 · When to Use

当论文报告多种服务系统在不同模型和数据集上的吞吐量时，用相邻柱展示同一条件下的系统差异，用共用刻度保留跨模型的绝对性能差距。以 Qwen2-7B 的 Games 组为例，BAT 与 RE 的柱高约为 30 和 13 QPS，对应文中约 2.3 倍的峰值提升。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| 三种模型 | 横向面板各以模型名称为标题，共用纵轴范围 | `MODELS`、`draw_panel()` |
| 四个数据集 | 每个面板依次排列 Games、Beauty、Books、Industry 四组柱 | `DATASETS`、`LAYOUT["group_step"]` |
| RE、UP、IP、BAT | 四色依次配合大圆环、网格、小圆环、斜线；顶部图例复用柱身纹理 | `METHODS`、`PALETTE`、`swatch()` |
| 吞吐量及相对 UP 最高约 1.6 倍的加速 | 零基线柱高表示绝对 QPS，同组 BAT 与 UP 的柱高比表示加速比 | `MODELS` 中的 QPS、`LAYOUT["px_per_qps"]` |

同段提及的 58% 缓存命中率对应论文 Figure 6。Figure 5 的纵轴统一表示每秒查询数。

## 可迁移改造点 · Adaptation Guide

1. 替换 `MODELS` 中的模型名和实测值。每行对应 `DATASETS` 中一个数据集，每列对应 `METHODS` 中一种方法。
2. 按最大吞吐量统一设置 `LAYOUT` 的 `ticks` 和 `px_per_qps`。改变面板或数据集数量时，调整画布宽度、`panel_step`、`panel_width` 和 `group_step`。
3. 增减方法时，更新 `draw_panel()` 的柱组居中偏移及 `main()` 的图例位置。用 `PALETTE` 调色，在 `swatch()` 中定义纹理，用 `FONTS` 调整字体。

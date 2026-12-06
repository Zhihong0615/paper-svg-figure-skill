# 分组带宽柱与缓存容量双轴折线 / Bandwidth bars with cache-size overlays

**论文来源 / Source**　*SkipOPU: An FPGA-based Overlay Processor for Large Language Models with Dynamically Allocated Computation*，FPL26，图 9，第 21 页。

**原图题注 / Caption**　“Fig. 9. Effective memory bandwidth for KV cache with different mapping and scheduling options.”

**复现指标 / Fidelity**　1821 × 687 px，ink_iou = 0.9610，mae = 2.10。数据值由原图中的柱高与点位估读。

## 适用原文场景 / When to Use

当段落讨论不同映射或调度方案的有效带宽，并需要交代各实验配置对应的 KV 缓存容量时，可用并排柱比较方案，用折线追踪容量。读者先在组内对照柱顶，再沿同一轮配置扫描观察两条容量曲线的间距。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文或图中概念 | 视觉编码与读法 | Python 参数 |
|---|---|---|
| 配置对，如 [128, 256] | 每个横轴位置对应一组实验。第一项固定，第二项递增 | `CASES` |
| 映射与调度方案的有效带宽 | 每组四根柱共用左轴 GB/s，依次表示 Dense、Sparse+Int.、Sparse+Token、SkipOPU | `BANDWIDTH`、`bandwidth_y()` |
| SkipOPU 的双色柱 | 蓝色柱段上接灰色柱段，图例以对角双色方块标识此系列 | `BANDWIDTH` 每行末两列分别给出蓝段顶和整柱顶 |
| 稀疏与稠密 KV 缓存容量 | 红线空心圆和蓝线空心三角共用右轴 MB。配置对第一项切换时折线断开 | `CACHE_MB`、`cache_y()` |
| 460.8 GB/s 参考值 | 横向红色虚线与右端数值标注，便于对照各方案柱顶 | `REFERENCE_GBS` |

## 可迁移改造点 / Adaptation Guide

- **替换实验数据**　按相同顺序更新 `CASES`、`BANDWIDTH` 和 `CACHE_MB`。如新论文为双色柱段给出了物理含义，可在 `draw_legend()` 中补充。
- **调整量程**　在 `LAYOUT` 中设置左轴起点与两轴比例，并同步修改 `draw_chart()` 的刻度范围及单位。原图的带宽轴从 200 GB/s 起读。
- **改变版式**　用 `first_center`、`pitch`、`bar_width` 配置组位置、间距及柱宽。用 `PALETTE`、`FONTS` 统一外观，按新图的对照值更新 `REFERENCE_GBS`。

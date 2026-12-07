# 双指标分组柱状图 · Paired grouped bar charts

**论文来源**　*Bat: Efficient Generative Recommender Serving with Bipartite Attention*，ASPLOS 2026。  
**原图图注**　“Figure 7. Impact of HRCS Item Cache Placement”  
**复刻验证**　1144 × 387 px，ink_iou = 0.9546，mae = 2.86。

## 适用原文场景 · When to Use

当论文用一个系统指标和一个机制指标解释同一组实验时，可将两者并排展示，并保持实验条件与方法顺序一致。本文在 10 Gbps 下的结果尤其说明问题：BAT-Hash 的命中率约为 53%，高于 BAT 的 51%，吞吐量却只有约 86 QPS，低于 BAT 的 121 QPS。原文将这一差距与网络通信开销联系起来。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念或论断 | 视觉编码 | 对应代码 |
|---|---|---|
| 改变 HRCS item cache 的放置策略 | 每组从左到右依次为黄色横线加斜线的 BAT-Replicate、红色空心点的 BAT-Hash、蓝绿色斜线的 BAT | `SERIES`、`PALETTE`、`swatch()` |
| 10 Gbps 与 100 Gbps 两种网络条件 | 两个面板沿横轴使用相同的带宽分组和组内顺序 | `BANDWIDTHS`、`LAYOUT["centers"]` |
| BAT 相对 BAT-Replicate 的吞吐量分别提高 10% 和 16% | 左图比较同组第一、第三根柱的柱顶读数，约为 110 → 121 和 110 → 128 QPS | `PANELS[0]["values"]` |
| 用户 KV 缓存空间增大，命中率随之提升 | 右图用独立百分比纵轴展示结果，BAT 的柱顶在两个带宽下均高于 BAT-Replicate；缓存容量是正文给出的解释 | `PANELS[1]` |

## 可迁移改造点 · Adaptation Guide

替换 `PANELS` 中的标题、单位、纵轴范围、刻度和数据。每个 `values` 的行对应一个带宽，列按 `SERIES` 排列。原图两条纵轴分别从 75 QPS 和 40% 起，复用时应按新数据选择范围，并用柱顶数值计算相对增幅。

替换实验条件时同步修改 `BANDWIDTHS` 和 `LAYOUT["centers"]`。用 `bar_width` 调整组间留白，用 `PALETTE`、`FONTS` 和 `hatch_pitch` 调整配色、字号和纹理间距。运行 `python3 draw.py` 即可重建 SVG。

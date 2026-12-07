# 共享纵轴的分面分组柱状图 / Faceted grouped bar chart

**论文 / Source**　*Bat: Efficient Generative Recommender Serving with Bipartite Attention*, ASPLOS 2026, p. 10.

**原图题注 / Caption**　“Figure 6. System Cache Hit Rate Comparison across Datasets for Different Models”

**复刻指标 / Fidelity**　1907 × 447 px，ink_iou = 0.9656，mae = 2.75（RGB 通道按 0–255 计）。

## 适用原文场景 / When to use

当段落同时讨论多个模型、数据集与服务方法，并用同一指标比较各方法时，可用模型分面、数据集分组，让读者沿共享刻度比较柱高。正文所述的最高 58% 命中率，可定位到 Llama3-1B 面板中 Games 组的 BAT 柱。同段所述的 2.3× 和 1.6× 加速属于 Figure 5 的吞吐量比较。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 图中编码 | Python 入口 |
|---|---|---|
| 三种模型下的系统表现 | 每个模型一个面板，模型名置顶，三个面板共享纵轴范围 | `MODELS`、`panel()` |
| Games、Beauty、Books、Industry | 各面板横轴采用相同的四组类别和顺序 | `DATASETS` |
| RE、UP、IP 与 BAT | 共用图例，以黄色大圆环、绿色方格、红色小圆环、蓝色斜线区分方法 | `METHODS`、`PALETTE`、`hatched_box()` |
| Cache Hit Rate (%) | 百分比决定柱高，每隔 20 个百分点画一条水平网格线 | `MODELS` 中的数值、`panel()` 的纵轴换算 |
| BAT 最高达到 58% | Llama3-1B × Games 的蓝色斜线柱顶略低于 60% | `MODELS["Llama3-1B"][0]` |

## 可迁移改造点 / Adaptation guide

- 修改 `MODELS` 和 `DATASETS` 替换实验数据。每行对应一个数据集，行内数值依照 `METHODS` 排列。本复刻从原图刻度与柱顶回读整数百分比。RE 在各组均无可见柱高，按零绘制。
- 修改 `LAYOUT` 中的 `ymax` 及 `panel()` 的刻度和轴标题，可切换指标或单位。增减数据集或模型时，同步调整类别间距、面板间距和画布宽度。
- 修改 `PALETTE` 与 `hatched_box()` 可更换配色和纹理，图例与数据柱共用同一绘制函数。通过 `FONTS` 统一调整标题、图例和刻度字号。

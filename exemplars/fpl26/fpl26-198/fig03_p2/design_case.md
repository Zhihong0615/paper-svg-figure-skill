# 对照式邻域消息传递图 / Paired neighborhood message passing

**论文来源**　*DGNNFlow: A Streaming Dataflow Architecture for Real-Time Edge-based Dynamic GNN Inference in HL-LHC Trigger Systems*，FPL 2026，第 2 页，图 3。

**原图注**　“Fig. 3. The EdgeConv operation, adapted from [3].”

**复现指标**　1002 × 340 px，ink_iou = 0.9334，mae = 0.65。

## 适用原文场景 / When to Use

当段落说明某个图算子如何利用相连节点的嵌入计算逐边消息，并更新中心节点时，可在公式旁并排画出同一个局部邻域。本文以 L1DeepMETv2 的核心算子 EdgeConv 为例。读者可以沿同一编号对照左侧的邻居特征与右侧的边消息。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | 对应实现 |
|---|---|---|
| 相连的节点提供成对嵌入 | 深蓝中心与五个浅蓝邻居用红线相连，每个端点旁标出相应的 x 变量 | `NEIGHBORS`、`node()`、`label()` |
| EdgeConv 作用于这个邻域 | 灰色横箭头标注算子名，两侧复用同一组节点坐标 | `operation` 组、`panel()`、`LAYOUT["panel_dx"]` |
| 每条边由其两端的嵌入计算消息 | 右侧每条洋红色箭头旁的 e 带有中心与邻居的下标，箭头指向中心 | `link()`、`label(..., message=True)` |
| 中心节点得到更新 | 中心由深蓝转为绿色，变量由 xᵢ 变为 x′ᵢ | `PALETTE["updated"]`、`updated-embedding` 组 |

## 可迁移改造点 / Adaptation Guide

- **邻域与编号**　增删或重排 `NEIGHBORS` 条目，每项依次指定节点位置、邻居标签基线、边的起止点和消息标签基线。列表顺序决定两侧共用的邻居编号。
- **算子与消息方向**　在 `build()` 的 `operation` 组更换算子名，在 `panel()` 中以接收端为 `link()` 的终点。
- **版式与样式**　用 `LAYOUT` 调整画布、面板间距、圆半径和箭头尺寸，用 `PALETTE` 和 `FONTS` 统一节点、边及下标样式。

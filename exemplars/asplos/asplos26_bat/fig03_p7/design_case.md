# Bat · 计算与缓存分离的推理服务架构

**Archetype** — Compute–storage disaggregation with hotness-aware dispatch  
**Source** — *Bat: Efficient Generative Recommender Serving with Bipartite Attention*, ASPLOS 2026, p. 7, §5.1  
**Caption** — “Figure 3. Overall Architecture of Bat.”  
**Replica** — 1003 × 549 px · ink_iou **0.9454** · mae **4.07**（RGB 通道，0–255）

## 适用原文场景 · When to Use

当论文需要解释“一次请求如何根据缓存状态选择计算路径，以及所需数据从哪里到达计算端”时，可采用此图式。Bat 将控制决策放在左侧，将计算与存储上下排列在右侧。读者可以从同一个请求入口追踪调度与传输两条路径，并看出哪类缓存支撑哪种注意力模式。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | 对应绘图结构 |
|---|---|---|
| 请求包含用户 ID 和候选物品 ID | 两个输入箭头汇入淡黄色调度器 | `inputs`、`scheduler`、`control_arrow()` |
| 调度器查询热度和索引，决定注意力模式 | 双向查询箭头连接元数据服务，服务内部两行分别显示 Cache Hotness 与 Cache Index | `control`、`metadata` |
| 调度器派发计算，元数据服务发起 KV 传输 | 两条水平细箭头分别指向推理层和缓存层，以动词标明职责 | `LABELS["control"]`、`control_arrow()` |
| Bipartite Attention 支持两种前缀 | 虚线框内并排放置蓝色用户前缀与粉色物品前缀模块，与下方两类缓存对齐 | `user-prefix`、`item-prefix` |
| 计算与存储解耦，可分别部署多个 worker | 两个独立外框以 M、N 标示实例数。实线空心上箭头表示读，虚线空心下箭头表示后台写 | `inference`、`storage`、`block_arrow()` |
| 缓存池分配给物品和用户，图中进一步区分放置策略 | User Cache 与冷物品同为浅灰色，表示分片。热物品用深灰色表示复制 | `user-cache`、`item-cache`、`hot`、`cold`、`legend` |

## 可迁移改造点 · Adaptation Guide

- **修改角色与布局**：在 `LAYOUT` 中调整组件边界与圆角，在 `LABELS` 中修改名称、文字中心和基线。新增组件时，在 `build()` 对应组的组件列表中登记。
- **修改路径**：在 `build()` 中调整 `control_arrow()` 的起终点及 `block_arrow()` 的尖端位置、方向和尺寸。保留计算模块与对应缓存的纵向对齐。
- **修改视觉编码**：在 `PALETTE` 中统一更新模块与图例颜色，在 `FONTS` 中调整字体和比例。若新系统改变缓存读写或复制策略，同步修改箭头样式、缓存色块与底部图例。

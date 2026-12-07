# 迭代间迁移与迭代内重叠 · Paired execution timelines

**论文**　*L²C²: Enhancing Large-scale Chiplets for Agent Long-Context LLM Inference with Sparse and Distributed Attention*，ICCAD 2026，第 6 页。原图题为 “Figure 10: Dynamic KV cache balancing methods.” [论文上下文](paper_context.md)

**复现结果**　画布为 1036 × 289 px。最终渲染的 `ink_iou` 为 **0.9486**，`mae` 为 **4.06**（RGB 通道范围 0–255）。[验证数据](metrics.json)

## 适用原文场景 · When to use

当论文需要解释“一项工作原先延长了关键路径，重新调度后可以藏进另一资源的空闲窗口”时，可并排画出两种时序。本例的论证依赖两个时间关系：发送端在稀疏注意力（SpAt）期间已读到热块，接收端又因访存较少而提前完成 SpAt。两条芯粒泳道及其间的通信区能同时交代数据从哪里来、何时到达、何时写入内存。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中如何辨认 | 绘图代码 |
|---|---|---|
| 固定间隔解码后再做均衡 | 左图用省略号跨过中间迭代。decode n 的 FFN 后出现独立读写区，上方灰括号标出额外耗时 | `basic()`、`LAYOUT["migration"]` |
| OLC 发送热块，ULC 回送等量冷块 | 交叉橙箭头连接两端的读与写。红色 hot、蓝灰色 cold 区分两种块，浅绿 NoI 区表示通信 | `basic-block-exchange` 分组、`arrow()`、`PALETTE` |
| 从 SpAt 已取回的块中选择少量热块 | 右图红虚框嵌入蓝色 SpAt 条内。橙箭头从此处出发，每次仅指向接收端 | `agile()` 中的虚线矩形与迁移箭头 |
| ULC 可利用提前完成 SpAt 的时间写入热块 | 左图短 SpAt 后的斜线区表示闲置；右图相应窗口出现紫色 hot block 写入段，并与 OLC 的 SpAt 在水平方向重叠 | `idle()`、`agile_write`、`agile-decode-i` 分组 |
| 随注意力热点变化，芯粒角色可以互换 | 从 decode i 到 decode j，上下泳道的 OLC、ULC 标签互换，迁移箭头随之反向 | `agile_i`、`agile_j`、`LABELS` |

## 可迁移改造点 · Adaptation guide

1. 在 `LAYOUT` 中调整迭代边界、迁移段、泳道高度和画布。若新论文提供实测时长，用统一的时间比例生成左右端点，并据此移动箭头和括号。
2. 在 `basic()` 与 `agile()` 中修改操作顺序、收发方向和重叠范围。只有当接收与写入能在可用窗口内完成时，才将该段标为 *latency-hidden*。
3. 在 `LABELS` 中按 SVG 分组更新术语与文字基线，在 `FONTS` 和 `PALETTE` 中调整字体与颜色。增删操作类别时，同步更新 `axis_and_key()` 的图例。

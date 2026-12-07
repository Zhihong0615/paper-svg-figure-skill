# 稀疏注意力热点与分配策略对照 / Sparse-attention hotspots and token assignment

**论文**　*L²C²: Enhancing Large-scale Chiplets for Agent Long-Context LLM Inference with Sparse and Distributed Attention*，ICCAD 2026，Fig. 9。  
**原图注**　“Figure 9: Imbalanced memory access in the decoding stage.”  
**复现指标**　1037 × 426 px，ink IoU **0.9441**，MAE **4.41**（RGB 通道平均绝对误差，0–255）。[测量结果](metrics.json)

## 适用原文场景 / When to use

当段落需要解释“计算量已经均衡，为什么解码时某个 rank 仍要读取更多 KV”，可先画出一次解码会命中哪些序列位置，再并排比较两种分配策略。读者可以沿着同一个热点，从注意力模式追踪到它所在的内存 rank。

Use this pattern when a placement decision made during prefill determines which ranks serve frequent KV reads during decoding. Keep the query and KV axes aligned across policies so readers can compare both the number of selected blocks and their ownership.

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码及阅读方式 | 源码位置 |
|---|---|---|
| Token sink 与局部上下文 | (a) 的浅黄竖带表示序列开头，斜带表示 query 附近的 KV。橙色虚线表示被选中的 attention。 | `sequence_panel()`、`selected-attention` 组 |
| 新 token 优先读取首尾 KV | 底部灰行与两条高概率带相交。红虚线圈和下方红括线将两端热点归到同一 rank。 | `hot-kv-cache`、`kv-rank-bands` 组 |
| Head-tail 平衡 full attention 的计算量 | (b) 的六行逐行增加一个着色格。同色弧线将首尾 query 配对，两行的着色格总数恒为七。 | `ASSIGNMENTS["head-tail"]`、`matrix()` |
| Interleaved 分散 KV 热度 | (c) 按三个 rank 轮换着色。Q3–Q6 各选三个 KV，红括号标出相同计算量。Q1、Q2 可用的历史较短，灰括号标出长序列中占比很小的前缀。 | `ASSIGNMENTS["interleaved"]`、`row-callouts` 文字块 |
| 计算均衡与访存均衡是两个判据 | 底部按策略分别列出 comp 与 mem-acc。虚线框强调 SpAt 行，红色哭脸与绿色笑脸指示解码访存从失衡到均衡。 | `workload()`、`face()`、`TEXT["workload"]` |

## 可迁移改造点 / Adaptation guide

- **换工作负载**　编辑 `ASSIGNMENTS`。每个条目的第一项给出各 query 的 rank，第二项列出每行选中的 KV 列号（从 0 开始）。例如改变 top-k 时，同时更新括号覆盖的行和计算量结论。
- **换热点模式**　在 `sequence_panel()` 中调整概率带、选择虚线及其与灰行的交点，再把红色热点标记移动到相应位置。
- **换版面与术语**　用 `LAYOUT` 调整画布及网格边界，用 `PALETTE` 配色，用 `FONTS` 和 `TEXT` 调整字体、文字与基线。改变 rank 数量时同步更新行号颜色、配对弧线和图例。

# 解码器总览与双局部展开 / Decoder overview with two detail panels

**论文来源 / Source**　*SPIMOE: Exploiting Hybrid Sparsity for Reasoning MoE Inference on Heterogeneous PIM Architectures*，ICCAD 2026，第 2 页图 1。  
**原图图注 / Caption**　“Figure 1: Model structure of MoE transformer.”  
**复现指标 / Metrics**　840 × 804 px，ink_iou = 0.9956，mae = 3.13。

## 适用原文场景 / When to Use

当段落同时说明“一个子层位于模型的什么位置”和“每个 token 如何选择执行分支”时，可采用这种布局。左侧用残差连接交代 Attention 与 MoE FFN 在解码器中的位置；右上展开专家选择，右下用相同的自下而上阅读方向展开多头注意力。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 语义 | 视觉编码 | draw.py 中的位置 |
|---|---|---|
| MoE 是解码器内的前馈子层 | 绿色 MoE FFN 方框位于第二条残差支路内，斜虚线将它连到路由详图 | `decoder()` 中的 `moe-block`、`detail-leaders` |
| 路由器为每个 token 选择 top-k 专家 | 从 Input 沿实线向上读 Gate、Scores、Top-K、Routing，分步呈现打分和选择 | `mixture()` 中的 `router-flow` |
| 候选专家有多个，计算取决于路由选择 | 并排的 E₁、E₂、Eₙ 与省略号表示候选池；Routing 分支与 Activate 标注交代选择关系，Weighted Sum 汇合输出 | `expert-bank` 与 `router-flow` |
| 多头注意力合并各头输出 | 投影组接入叠放的注意力框，侧边标记 h，上方通过 Concat 和 Projection 输出 | `attention()` 中的投影栈与 `attention-heads` |

## 可迁移改造点 / Adaptation Guide

- **替换模型主干**　在 `decoder()` 的模块列表中修改标签、边界与文字基线，按新子层的位置移动残差折线、加法节点与斜虚线的端点。
- **替换路由策略**　在 `mixture()` 修改打分、选择、聚合节点和箭头。调整示意专家时，同步修改 `LAYOUT['expert_centers']`、下标列表及省略号位置。图中的三个专家框表示候选池，k 表示每个 token 选中的专家数。
- **复用多头展开**　`LAYOUT['projection_centers']` 控制投影组的横向对齐。改变分支数量时，同步调整 `attention()` 中各分支接入注意力框的位置。
- **统一版式**　`LAYOUT` 保存画布与面板边界，`PALETTE`、`FONTS` 和 `HEAVY`、`LIGHT` 分别控制色彩、字体与线宽。

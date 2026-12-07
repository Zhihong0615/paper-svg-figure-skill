# 时序快照与双计算核展开 · Temporal snapshots with kernel details

**Paper** — *DiTile-DGNN: An Efficient Accelerator for Distributed Dynamic Graph Neural Network Inference*, ISCA 2025, Figure 1.

**Original caption** — “Figure 1: (a)An example of a classic DGNN model, (b) a GNN computation kernel, and (c) an RNN computation kernel.”

**Replica** — 1031 × 653 px · ink IoU **0.9961** · RGB MAE **4.36** on the 0–255 scale.

## 适用原文场景 · When to use

当一段论文同时解释“每个时间步怎样处理当前图”和“前一时刻的信息怎样传到下一步”时，可以把两种依赖沿不同方向展开。本例每列自上而下呈现快照、GCN 表示和 RNN 状态，横向箭头只传递隐藏状态。右侧两个局部图解释两种计算核的内部运算，使读者能从整体数据流追到单个顶点的计算。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | 生成位置 |
| --- | --- | --- |
| 离散快照 G¹、G²、Gᵀ 随时间变化 | 同一顶点保持字母和颜色，新增关系用红线，删除关系用虚线与红叉，省略号跨过中间时刻 | `snapshot()`、`overview()` |
| GNN 从当前快照生成 Zᵗ | 蓝色向下箭头经过紫色 GNN 框和深蓝色 GCN 层，连接逐顶点排列的特征矩阵 | `overview()`、`matrix()` |
| RNN 结合当前 Zᵗ 与前态 Hᵗ⁻¹ | 每个青色 RNN 框从上方接收特征、从左侧接收状态。末列红底矩阵突出最终特征 | `broad_arrow()`、`MATRICES` |
| GCN 先聚合邻居特征，再用权重组合 | 上半部的向量条汇入加号，下半部的连通层和 W₁ 表示共享的权重变换 | `gcn_panel()`、`channel_strip()` |
| LSTM 维护顶点的时间状态 | 蓝线传入前一隐藏态，橙线传入当前特征，绿线传递细胞状态。四条分支通过加法、乘法、Sigmoid 和 Tanh 产生新状态 | `rnn_panel()`、`GATES`、`operator()` |

## 可迁移改造点 · Adaptation guide

- **换图序列**：在 `snapshot()` 修改顶点、边和更新标记，在 `overview()` 同步修改时间上标与省略号。用 `PALETTE` 保持顶点跨快照配色一致。
- **换特征形状**：`MATRICES` 指定各矩阵的外框、行位置和末行颜色。`row()` 控制可见特征维度，`dots()` 标记省略部分。
- **换计算核**：在 `gcn_panel()` 调整输入向量和汇聚关系。若将 LSTM 换成 GRU，同时更新 `GATES`、`rnn_panel()` 中的状态连线和输出标签。
- **换版式与文字**：`LAYOUT` 定义画布及面板边界，面板内坐标以参考图像素为单位。`FONTS` 和 `LETTERING` 控制原图标签的字体与字距，新标签可直接使用 `label()`。运行 `python3 draw.py` 重新生成 SVG。

# 双阶段注意力数据流 / Two-stage attention dataflow

**论文 / Source**　*FSGen: Agile Fused and Sparse Accelerator Generator with Accurate Power Model for LLM Applications*, DAC 2026，图 2。

**原图图注 / Caption**　“Figure 2: Typical attention flows. (a) Prefill-Stage Multi-Head Attention (b) Decode-Stage Multi-Head Attention.”

**复刻指标 / Fidelity**　1031 × 623 px，ink IoU **0.9438**，MAE **3.34**（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当段落同时解释算子依赖和张量形状时，可把两个执行阶段上下对齐。FSGen 的例子中，预填充一次处理多个查询位置，解码每步只处理一个查询位置。让读者沿同一列比较 Q 和 P 的行数，再沿缓存支路追踪历史 K、V 的来源，就能解释解码阶段为何仍需访问整个键值序列。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| Prefill 与 decode 的查询长度分别为 n 和 1 | 粉色输入从方阵缩为单行，青色输出也随之变为单行 | 两组 `TENSORS` 的 `input` 与 `output` |
| KVQ 投影及多头转置 | 三条平行支路依次经过投影框和 T(1,0,2) 框，再连向不同颜色的张量 | `BOXES`、`ROUTES`、`LABELS` |
| 迭代维度与多头结构 | 下标给出维度，分排或叠放的网格表示多个头。P 从 h×n×n 变为 h×1×n | `grid()`、`head_pitch`、两层 `scores` |
| S₁ 得分计算、S₂ softmax、S₃ 输出矩阵乘法 | Q 和 K 汇入 P = SM(KQ)，黄色 P 与粉色 V 再汇入输出框。底部长线送入残差 x | `softmax`、`map` 和对应的 `ROUTES` |
| 解码时复用历史键和值 | 金色 K Cache、V Cache 各自连入已有的多行网格，与当前步的单行 K、V 对齐 | `decode` 中的缓存框、分段张量及箭头 |

## 可迁移改造点 / Adaptation Guide

- **改变张量形状**　修改 `TENSORS` 的列数、行数、头数与单元格尺寸，同步更新 `LABELS` 的维度下标。网格呈现维度关系，实际规模由下标给出。
- **改变计算路径**　在 `BOXES` 中增删算子，用 `ROUTES` 的折点连接生产者和消费者。缓存位置应靠近其读取端。
- **调整版面和样式**　用 `LAYOUT` 设置画布、头间距及分隔线，用 `PALETTE` 与 `FONTS` 统一填色和字体。运行 `python3 draw.py` 重新生成可编辑 SVG。

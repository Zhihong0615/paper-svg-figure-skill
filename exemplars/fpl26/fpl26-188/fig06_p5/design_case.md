# 两阶段脉冲注意力数据通路 · Two-stage spike attention datapath

| 图例信息 | 内容 |
|---|---|
| 论文来源 | *ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression*, FPL 2026, p. 5 |
| 原图注 | Fig. 6: Implementation of the Attention Core. |
| 复现指标 | 1079 × 631 px · ink_iou **0.9460** · mae **4.37** |

## 适用原文场景 · When to Use

当论文描述“逐元素计算 → 沿一维归约 → 用短向量控制后续计算”时，此图式让读者能逐位核对算子的作用。ExSpike 在回写 V 时读取相应的 K，即时生成 KV mask，再将其压缩成每个输出通道一位的状态。图中从四行 mask 到单行 status 的变化解释了为何阶段间只需传递一个可由本地寄存器保存的短向量。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 论文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| K、V 在相同位置均有脉冲 | 两个输入矩阵在相同坐标着绿，经 Element-wise AND 汇合。绿色位置在 mask 中均为 1 | `DATA["mask"]`、`matrix()` |
| 回写期间即时生成 mask | “KV Mask (on-the-fly)” 标记结果，红箭头穿过各示例列 | `signal-labels`、`column-reduction` |
| 每列只保留一个 OR 结果 | 红色折线通往单行 KV Status。每列任一位置为 1，该列状态即为 1 | `DATA["status"]` |
| 同一状态向量作用于 Q 的每一行 | Q 中紫色整列对应使能通道。经过 Row-wise AND 后，仅输出中保留的 1 着紫 | `DATA["q"]`、`DATA["output"]` |
| 两级计算间只传 KV 状态 | 两个虚线框划分阶段，一条黑色折线把 status 接入右侧算子 | `frame()`、`logic-connections` |

## 可迁移改造点 · Adaptation Guide

- **替换样例**　编辑 `DATA` 中等形状的 K、V、Q 位串，用 `.` 表示省略列。脚本按位生成 mask、status 和输出。
- **调整版式**　用 `LAYOUT` 中的 `origins`、`columns` 和 `rows` 设置矩阵锚点与分隔线。变更行列数量时，同步更新 `COLUMN_OFFSETS`、`BASELINE_OFFSETS`、归约箭头及算子接线端点。
- **调整视觉语言**　在 `PALETTE` 中分别指定相交事件、使能通道与归约箭头的颜色，在 `FONTS` 中调整数字和标签字号。运行 `python3 draw.py` 重新生成 SVG。

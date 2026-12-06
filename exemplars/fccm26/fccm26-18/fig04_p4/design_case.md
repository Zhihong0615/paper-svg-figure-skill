# 双码本预计算与查表推理 · Two-codebook lookup inference

**论文来源 / Source** — *LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs*, FCCM 2026, Fig. 4.

**原图图注 / Caption** — “Fig. 4. Linear projection with both activation and weight vector quantization with 2D lookup tables.”

**复刻指标 / Final metrics** — 1084 × 589 px，ink_iou = 0.9664，mae = 3.04（RGB 通道范围 0–255）。

## 适用原文场景 / When to Use

当论文要解释“哪些计算可提前完成，以及一组实际输入如何复用结果”时，可并列画出预处理与推理两个阶段。本文的两个索引来源不同：权重索引预先存储，激活索引由当前输入决定。沿一组具体数值走完查表与累加，读者就能判断表项的含义。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文语义 | 视觉编码 | 绘图位置 |
|---|---|---|
| 为权重与激活分别生成码本 | 蓝色权重矩阵、粉色训练激活矩阵及对应码本；两个蓝色 1 分别标注聚类与可微学习 | `matrices()`、`codebooks()`、`annotations()` |
| 提前计算两组质心的点积 | 两个码本汇入乘号，绿色二维表用行列标题表示两组索引 | `connections()`、`lookup_tables()` |
| 推理时寻找最近的激活质心 | 橙色矩阵中的输入 (6, 3) 经红色虚线指向码本中的 (6, 2)，得到索引 0 | `matrices()`、`connections()` |
| 权重索引与激活索引共同定位表项 | 青色权重索引列给出 0，红框标出 (0, 0) 处的 18，对应 (2, 3) 与 (6, 2) 的点积 | `codebooks()`、`lookup_tables()` |
| 将取出的值累加到输出 | 从 18 引出的红色虚线经加号抵达紫色缓冲区，红色 4 标注该步骤 | `connections()`、`annotations()` |

## 可迁移改造点 / Adaptation Guide

- **替换算法示例**：同步修改 `matrices()` 的输入与索引、`codebooks()` 的质心，以及 `lookup_tables()` 的点积和高亮单元。手算一次示例以核对索引与输出。
- **调整布局和维度**：在 `LAYOUT` 修改画布、面板与阶段分界线。内部网格、连线端点、尺寸括号和标签使用绝对坐标，移动面板时需同步更新。`grid()` 可调整列宽、行数与行高。
- **替换样式与流程**：用 `PALETTE` 与 `FONTS` 统一调整色彩和字体，在 `annotations()` 修改步骤名称及编号，在 `connections()` 修改数据流向。

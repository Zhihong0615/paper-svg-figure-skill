# 从权重向量到线性投影 · Weight vector quantization

**图式 / Archetype**　上下对齐原始与重建矩阵，用同一个向量示例贯穿离线编码和推理解码。  
**来源 / Source**　*LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs*，FCCM 2026，图 2。  
**原图注 / Caption**　“Fig. 2. Linear projection with weight vector quantization.”  
**复刻验证 / Fidelity**　980 × 684 px，ink IoU **0.9732**，MAE **2.45**（RGB 通道范围 0–255）。

## 适用原文场景 / When to Use

当论文段落同时介绍“压缩时存什么”和“推理时如何恢复并使用权重”，可把码本、索引和重建矩阵画在同一幅图中。本例让读者跟随一个具体数值：向量 (1, 3) 编码为索引 0，查码本得到质心 (2, 3)，随后重建权重参与线性投影。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应绘图代码 |
|---|---|---|
| 将 M × D 权重矩阵划分为长度为 v 的向量，每 G 个向量共享一码本 | 淡蓝矩阵中的窄列表示向量，大括号标注 M、D、v、G。示例取 v = 2、G = 4 | `matrix()`、`brace()` |
| 聚类得到每组的 c_w 个质心 | 蓝色步骤 1 对应黄色码本。竖向质心值与下方索引逐列对应 | `codebooks()`、`vertical_value()` |
| 每个向量存为最近质心的索引 | 步骤 2 的蓝色虚线指向绿色索引表，每个格子记录一个索引 | `INDEX_ROWS`、`indices()` |
| 推理时按索引查码本并展开权重 | 步骤 3 的红色虚线从索引返回码本，再越过阶段分界进入青色矩阵。首列数值变为 (2, 3) | `encoding-and-decoding`、`reconstructed-matrix` |
| 重建矩阵与激活矩阵相乘 | 步骤 4 的两条实线在乘法节点汇合。激活上的 D 标明共享维度，向左箭头指向紫色输出 | `linear-projection`、`arrow()` |

## 可迁移改造点 / Adaptation Guide

- **换分组规模**　调整 `LAYOUT["group_size"]` 和 `LAYOUT["cell"]`，同步修改 `matrix()` 中可见组的位置及 G 括号跨度，保留上下矩阵对应关系。
- **换量化示例**　在 `build()` 的两次 `matrix()` 调用中替换原始向量和重建向量。更新 `codebooks()` 的质心、索引标签及 `INDEX_ROWS`，检查示例索引能选回目标质心。
- **换算子或版式**　用 `LABELS` 修改阶段说明，按新算子的输入输出更新 `linear-projection` 组中的箭头与运算符。面板边界由 `LAYOUT` 控制，颜色和字体分别由 `PALETTE`、`FONTS` 控制。

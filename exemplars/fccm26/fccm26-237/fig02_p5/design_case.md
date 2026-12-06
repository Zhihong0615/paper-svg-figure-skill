# 分栏式 FPGA 加速器架构图 · FPGA accelerator architecture

**论文来源 / Source**　GraphLeap: Decoupling Graph Construction and Convolution for Vision GNN Acceleration on FPGA，FCCM 2026，图 2。

**原图图注 / Caption**　“Fig. 2: Dataflow for the Graph Construction Engine and the Feature Update Engine, including the structure of the Graph Convolution Engine.”

**复现指标 / Fidelity**　1896 × 1347 px，ink_iou = 0.9995，mae = 3.32。狗的输入照片用可编辑矢量曲线和渐变重绘，毛发纹理是主要的可见差异。

## 适用原文场景 / When to Use

当架构段落同时说明输入与权重存在哪里、中间特征如何分块，以及哪些计算引擎处理这些数据时，可用三栏并置呈现整体结构。若某个引擎的内部并行结构是论文贡献的一部分，可在其框内展开阵列与互连。所给论文上下文仅含标题和图注，下表的具体布局与维度来自图面。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 语义 | 图面编码 | Python 绘图入口 |
|---|---|---|
| Vision GNN 的图像输入与层参数 | 绿色 HBM 栏内，上方为图像及张量维度，下方为权重格阵和参数公式 | `memory()`、`portrait()`、`equation()` |
| 输入与输出特征的分库存放 | 紫色栏内重复两组分层矩形，双向箭头标出 k 和 D/H，侧标给出 N × H 个 bank | `feature_bank()` |
| 聚合与 MLP 的局部工作空间 | 两个并排的小格阵共用高度标记 D/H，宽度分别为 2D/H 和 N | `scratchpad()` |
| 图注中的 Graph Construction Engine 与 Feature Update Engine | 橙色栏上下放置两个引擎框，FUE 内再嵌套 Gather、Graph Convolution 与 FFN 模块 | `compute()` |
| 图注强调的图卷积内部结构 | 在卷积模块内展开脉动阵列与聚合网格。前者以短箭头表示单元间传递，后者用外侧尺寸箭头标示规模 | `arrays()`、`arrow()` |

## 可迁移改造点 / Adaptation Guide

- **变更架构分区**　用 `LAYOUT` 调整画布、栏框、图像与缓存起点，再在 `memory()`、`buffers()`、`compute()` 中更新栏内标题和组件位置。`PALETTE` 与 `FONTS` 统一控制分组色与字族。
- **变更张量与并行度**　在 `feature_bank()` 修改分层数量和维度注释，在 `scratchpad()` 更新格阵坐标和宽度标签。若处理单元拓扑变化，同步调整 `arrays()` 的行列位置、连线终点与维度公式。
- **替换输入和算子**　在 `portrait()` 对应的位置放入新输入示意，用 `equation()` 的字符与基线偏移表更新上下标。在 `compute()` 中按新算子的所属层次组织 SVG 分组。

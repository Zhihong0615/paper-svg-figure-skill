# 分层 RTL 生成流程与硬件局部放大图 / RTL generation flow with hardware detail

**论文来源 / Source**　*FSGen: Agile Fused and Sparse Accelerator Generator with Accurate Power Model for LLM Applications*，DAC 2026，图 6，第 4 页。

**原图图注 / Caption**　“Figure 6: Our hardware generation flow. High-level design parameters are mapped into RTL hardware.”

**复刻指标 / Fidelity**　画布 1020 × 561 px，ink_iou = 0.9859，mae = 3.98。

## 适用原文场景 / When to Use

当段落说明生成器如何把高层参数逐步落实为硬件，而且需要交代哪些模块来自可复用模板时，适合采用此图式。FSGen 用 Chisel 自动生成面向注意力计算的 LLM 加速器核心 RTL。读者可以沿左侧找到设计决策，沿底部看到生成次序，再到右侧核对硬件的数据通路。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念或图中细节 | 视觉编码与阅读方式 | draw.py 入口 |
|---|---|---|
| 规格与约束限定设计空间 | 顶部两个桃色框各以蓝色箭头指向分析区 | `analysis()` |
| 融合算子的数据流与稀疏集合影响分块 | 两个上下排列的黄色框分别指向 Tiling Analysis，随后连接 PE、网络与存储拓扑 | `ANALYSIS` |
| 分析结果配置下游硬件 | PE Array、Sparsity、L1/Cache 三条带文字的箭头连接分析区和生成区 | `analysis()` |
| 基于模板自动生成 RTL | 绿色区域内按水平方向排列生成阶段，青色模板从下方向相应阶段供给输入。加号连接顶层生成与配套测试平台 | `GENERATORS`、`TEMPLATES`、`generation()` |
| 注意力计算落实为硬件数据通路 | 右上图呈现缓存、Score、Online Softmax 和输出。Score 两侧的虚线引出局部放大图，用 2 × 2 PE 阵列、信号线与加法节点呈现数据移动和规约 | `overview()`、`detail()` |

## 可迁移改造点 / Adaptation Guide

- **替换流程。** 在 `ANALYSIS`、`GENERATORS`、`TEMPLATES` 中编辑阶段名、文本行、框的位置和首行基线。增减模块时，同步调整 `analysis()` 和 `generation()` 中的箭头位置。
- **替换硬件实例。** 在 `overview()` 中更换运算单元和缓存标签，将虚线起点移至被展开的单元。在 `detail()` 中按新架构调整 PE 行列、信号方向与图例。
- **调整版式。** `LAYOUT` 控制画布与三个主面板，`PALETTE` 控制功能分区和信号配色，`FONTS` 控制字体。复用 `box()` 和 `arrow()` 可保持各层的视觉语法一致。

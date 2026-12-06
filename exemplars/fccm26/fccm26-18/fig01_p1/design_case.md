# 硬件资源失配与成对解决方案 · Hardware mismatch and paired solutions

**Paper** — *LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs*, FCCM 2026, Fig. 1.

**Caption** — “Motivations and challenges of memory-based computation for LLM inference on FPGA, with the corresponding solutions as the technical contributions in LUT-LLM.”

**复刻验证 / Fidelity** — 955 × 995 px · ink IoU **0.9675** · MAE **2.82** · 93.98% of pixels within 15 intensity levels in every RGB channel.

## 适用原文场景 / When to use

当引言需要同时说明「为什么值得换计算方式」和「换了以后还有什么问题」时，可用这一图式。本文先用跨代 GPU 性能和同代器件资源对比说明转向片上存储计算的动机，再把语言模型规模带来的两个困难，各自对齐到一个具体贡献。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文或图注中的主张 | 视觉编码 | Python 入口 |
|---|---|---|
| GPU 算法更新改变了 FPGA 的比较基准 | 两幅共享配色的柱图并排展示归一化能效和速度，保留两代 GPU 之间的 FPGA 参照柱 | `HISTORY`, `bar_panel` |
| V80 计算资源较少，却有更丰富的分布式片上存储 | BF16 算力、片上容量、每周期 32 位访问次数分别作图，各有量纲与刻度。蓝、橙两色始终对应 A100、V80 | `RESOURCES`, `charts` |
| 将推理转向基于存储的运算 | 横跨两列的绿色目标框把上方器件证据汇合为一句设计目标 | `LAYOUT["goal"]`, `LABELS` |
| 既有加速器扩展至 LLM 时，激活量化占存储，权重量化耗计算 | 左列以核网格和存储条呈现代价，同一行右侧以吞吐量–运算强度散点图引出激活–权重联合量化 | `grid_memory`, `challenge_one`, `model` |
| 质心搜索、查表累加和算子协调增加复杂度 | 下半部从左至右对照串行与并行搜索、分周期与合并查表，以虚线框内的注意力数据流呈现混合架构 | `centroid_chain`, `orchestration`, `hybrid` |

## 可迁移改造点 / Adaptation guide

- **换论据** — 在 `HISTORY` 和 `RESOURCES` 中替换柱值、量程、刻度间隔和标题，同时更新 `charts` 的设备图例及 `bar_panel` 的类别标签。本复刻按图中柱高重建数值，新论文应填入实测数据。
- **换机制** — 用 `grid_memory` 的核与存储参数表示资源配置，用 `centroid_chain` 的分支结构表示依赖或并行性。在 `model` 中替换示意点时，应一并调整轴标签。
- **换叙事与版面** — 在 `LABELS` 编辑文案、基线和字号，在 `LAYOUT` 调整横幅位置。保持每个红色挑战与对应蓝色贡献处在同一阅读行。图例、边框和字体由 `PALETTE`、`FONTS` 统一维护。

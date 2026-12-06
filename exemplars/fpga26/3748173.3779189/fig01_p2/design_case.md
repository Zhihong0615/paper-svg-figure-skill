# 从工作负载瓶颈到边缘产品 · Workload-to-product overview

**来源 / Source**　Jindong Li et al., *Hummingbird+: Advancing FPGA-based LLM Deployment from Research Prototype to Edge Product*, FPGA ’26, Figure 1. DOI 10.1145/3748173.3779189.

**原图图注 / Caption**　“Figure 1: Our proposed Hummingbird+ solution for MoE-based LLM deployment.”

**复现指标 / Fidelity**　2129 × 433 px，ink IoU **0.9395**，MAE **4.07**。板卡由透视投影的矢量元件重建，主要差异来自照片纹理和替代字体的字形。

## 适用原文场景 / When to Use

当系统论文论证某类模型可以在低成本硬件上实际部署时，读者需要同时判断资源需求、板卡配置和实测性能。本例先用三个工作负载说明瓶颈如何转向内存容量，再把 MoE 的 16 GB 空间需求与板载 24 GB 容量并置，最后展示该设计在既有工作中的位置。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文主张或图中证据 | 视觉编码 | 绘图入口 |
|---|---|---|
| ViT、稠密 LLM 和 MoE 的主导约束不同 | 三组结构图下对齐读数，用淡红底分别突出 33 GOPs、3.5 GB/tk、16 GB。底部箭头串起计算、带宽、容量三类瓶颈 | `workloads()`、`LABELS['workloads']` |
| 定制 PCB 采用 XCZU2CG 或 XCZU3EG，以 8 + 16 GB 内存容纳 GPTQ INT4 的 Qwen3-30B-A3B | 中栏以板卡图指明实物，型号、量化和 RAM 行给出具体配置 | `board()`、`LABELS['specifications']` |
| XCZU3EG 解码超过 18 token/s，预填充约 50 token/s，量产 BOM 约 150 美元 | 规格表将 Decode、Prefill 分行列出，末行标示 BOM。速度沿用原图的约数格式 | `LABELS['specifications']` |
| 以较少 FPGA 资源支持 30B 级模型 | 横轴表示 FPGA 资源，纵轴表示模型规模。红星与 30B、50K LUT 参考线对应，带名称的圆点定位既有工作 | `comparison()`、`LABELS['comparison']` |

## 可迁移改造点 / Adaptation Guide

- **换任务与数据。** 在 `LABELS` 中替换模型、读数、单位及标签位置。在 `workloads()` 中将高亮移到新工作负载的限制项，用 `stack()` 和 `layer()` 调整结构图。
- **换板卡。** 用 `LAYOUT['board']` 指定四角，在 `board()` 的板面坐标系中调整处理器、存储模块、接口和排针。投影会同步改变各元件的位置与透视。
- **换比较维度。** 在 `comparison()` 中移动点、参考线、分组椭圆和星标，并同步调整标签。原图使用相对位置表达资源与规模，新论文若需精确读数，应按新数据定义坐标刻度。
- **换版式。** `LAYOUT` 控制画布和分栏，`PALETTE` 控制语义配色。运行 `python3 draw.py` 即可重新生成 SVG。

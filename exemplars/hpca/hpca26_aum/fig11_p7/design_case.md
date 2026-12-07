# 离线建模与在线控制双泳道图 · Offline profiling and runtime control

**Paper** — *AUM: Unleashing the Efficiency Potential of Shared Processors with Accelerator Units for LLM Serving*, HPCA 2026, Fig. 11, p. 7.

**Caption** — “Fig. 11: Considerations of AUV and the workflow of two cooperative components of AUM.”

**Replica** — 2174 × 543 px · ink IoU **0.9697** · MAE **3.65**（0–255 色阶）。保留参考图上缘的裁切。

## 适用原文场景 · When to Use

当一段系统设计原文同时解释“后台测量得到什么”和“运行时如何用它作决策”时，适合使用双泳道图。AUM 的后台分析器把 AU 的三维变化归纳为参考模型。在线控制器结合当前请求的性能要求和模型信息，决定处理器放置与资源分配。两条泳道之间的箭头标出模型的使用位置。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python / SVG 对应项 |
|---|---|---|
| 共享处理器上的 LLM 服务 | 左上方用 Prompt、Token 两个请求示例表示输入，下行箭头接入 SLO Analyzer | `inference-queue`、`control-signals` |
| 三维 AUV | 用量模式为浅黄，频率干扰为浅蓝，资源瓶颈为浅绿。上下泳道复用这三色，可沿同一颜色找到对应操作 | `variation-dimensions`、`PALETTE`、`STAGES` |
| Background AU Profiler 表征并汇总变化 | 下泳道并列展示选择 AU、划分处理器、分析资源三个环节，各自的小箭头连接两个操作。AU Bucket 指向模型 | `profiler`、`au-bucket`、`auv-model` |
| 离线参考模型指导在线分配 | 模型框列出 Usage、Frequency、Resource、Performance、Power，向上箭头直接接入 Adjust | `auv-model`、`allocation-tuner`、`arrow()` |
| Runtime AU Controller 考虑当前状态 | 上泳道用带注释的箭头传递性能要求和处理器放置结果，折线箭头把共享决策送至硬件 | `runtime`、`control-signals`、`hardware-processor` |

## 可迁移改造点 · Adaptation Guide

- **替换变化维度**　同步修改 `PALETTE`、`draw_header()` 中的色块与 `STAGES` 的类别，让同一概念在三处保持同色。
- **替换处理流程**　在 `STAGES` 中调整模块与内部操作框，在 `LABELS` 中更新标题、标签及基线。跨模块的数据依赖和模型使用位置由 `draw_manager()` 中的 `arrow()` 端点决定。
- **适配版面**　用 `LAYOUT` 调整画布、泳道边界及裁切高度。顶部图标和示意曲线集中在 `draw_header()`。字体及复现原图字距的度量分别位于 `FONTS`、`ADVANCES`、`KERNING` 和 `GLYPH_METRICS`。

# 配对工作负载性能热图 · Paired-workload performance heatmap

**论文来源**　*Design Rules for Extreme-Edge Scientific Computing on AI Engines*，FPL 2026，Fig. 4。

**Original caption**

> Fig. 4. Performance analysis of GEMM workloads with batch size of 8 implemented in a single compute tile, to measure the performance impact of API-level tiling strategies. Each two-column group along the x-axis corresponds to a workload size, with the number of operations increasing linearly by 4096 across groups; the two workloads within a group have the same number of operations but differ in asymmetry (QK-larger vs QN-larger). The y-axis shows the aie::mmul API sizes (SM, SK, SN) that are legal for the datatype i8×i8. We observe that the APIs (4, 8, 8) and (4, 16, 8) achieve the best performance across all workload sizes, and spatial tiling with larger QN consistently yields better performance.

**复刻验证**　2082 × 654 px，ink_iou = 0.9768，mae = 3.48（RGB 通道范围 0–255）。

## 适用原文场景 · When to Use

当段落同时比较多种内核形状，并追问“运算量相同时，交换两个维度会怎样”时，可使用此图。沿一列从上向下读，可找出该工作负载下最快的 API；沿一行在白色间隔内左右读，可量化形状不对称带来的差异。例如，固定 API 为 (4,16,8)，从 (8,48,32) 换到 (8,32,48)，吞吐量从 66.06 升至 98.46 GOP/s。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 源码对应 |
|---|---|---|
| 单计算瓦片上的批量 GEMM，batch=8，i8×i8 | 标题交代固定条件，横轴列出空间瓦片 (8, Q_K, Q_N) | `TITLE`、`WORKLOADS`、`axis_title()` |
| 六种合法的 aie::mmul API 形状 | 每行一个 (S_M, S_K, S_N)；论文指出表现最好的两种形状并列在顶部 | `API_TILES` |
| 相同运算量下交换 Q_K、Q_N | 相邻两列共享一组，白色间隔区分工作量；末列 (8,128,128) 为对称单例 | `WORKLOAD_PAIRS`、`LAYOUT["separator"]` |
| 各组合的实测 GOP/s | 统一色标将低值映为紫色、高值映为黄色；格内保留两位小数以便精读 | `PERFORMANCE`、`cell_color()`、`draw_colorbar()` |

## 可迁移改造点 · Adaptation Guide

- 用新实验的合法内核形状替换 `API_TILES`，按工作量排序填写 `WORKLOAD_PAIRS`。程序展开互换的两个形状并省略重复的对称形状。若分组结构改变，在 `draw_heatmap()` 中同步调整白色间隔的位置。
- 按展开后的行列顺序填写 `PERFORMANCE`。更新 `COLOR_LIMITS` 和 `LEGEND_TICKS`，并按新值域调整格内黑白字的切换阈值。
- 在 `TITLE` 与 `axis_title()` 调用处更新实验条件和维度名称。用 `LAYOUT` 调整画布、矩阵边界和色条位置，用 `FONTS` 调整字号。

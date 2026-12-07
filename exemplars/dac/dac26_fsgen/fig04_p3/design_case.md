# 异构分块时序与缓存命中对照 / Tiling schedules and cache-hit cases

**论文来源**　*FSGen: Agile Fused and Sparse Accelerator Generator with Accurate Power Model for LLM Applications*，DAC 2026，第 3 页，§4.1.1–4.1.2。  
**原图图注**　“Figure 4: Fused operator dataflow optimizations.”  
**复刻指标**　1020 × 599 px，ink_iou = 0.9344，mae = 3.75。

## 适用原文场景 / When to Use

当论文同时解释「下游阵列为什么等待」和「命中中间张量后哪些计算可以跳过」时，可使用这组并列示意图。左侧固定 MM1 → MM2 的连接，比较两种分块下的数据到达节奏。右侧固定计算图，逐例改变已缓存的输入或中间结果。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 入口 |
|---|---|---|
| 相同分块使 MM2 等待上游数据 | 上排橙色块之间留白，双向箭头标出空档，红椭圆圈出受影响的时间段 | `pipeline`、`timing` |
| 缩小下游分块，使带宽与上游匹配时利用率最高 | 绿色公式标出 β、α 调整项；下排较薄的橙块依次对齐蓝块，便于对照上下两排的时序 | `EQUATIONS`、`timing` |
| 不同输入的缓存命中改变等待条件 | Wk、x、Wq 分别使用粉、绿、青色箭头；命中的输入换为灰色虚线，图下标出仍需等待的输入 | `CACHE_CASES`、`cache_case` |
| 中间结果可复用，所需计算随命中位置变化 | K 命中时一个前级 MM 变灰；KQ 命中时两个前级 MM 变灰；SM 命中时四个算子均变灰 | `CACHE_CASES` 中的已缓存级数、`PALETTE["cached"]` |

## 可迁移改造点 / Adaptation Guide

- 在 `pipeline` 中替换算子名与连线，在 `EQUATIONS` 中同步修改张量维度、上下标及绿色强调项。
- 按新数据流的生产和消费顺序调整 `timing` 中的块位置、宽高与圈注范围。原图使用示意时序，没有量化等待周期数。
- 在 `CACHE_CASES` 中设置各情形的输入颜色、复用级数、布局和说明。添加情形时，在 `cache_case` 的 `branch_offsets` 中设置两条汇入箭头的起点。若复用的算子不再是连续的前几级，将级数判断改为逐算子状态。
- 用 `LAYOUT` 调整画布和算子尺寸，用 `PALETTE` 与 `FONTS` 统一配色和字体。

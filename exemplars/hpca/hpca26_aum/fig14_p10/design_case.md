# 双层分组能效柱状图 · Nested grouped efficiency bars

*AUM: Unleashing the Efficiency Potential of Shared Processors with Accelerator Units for LLM Serving*，HPCA 2026，图 14，第 10 页。

> Fig. 14: Comparison of CPU performance-per-watt efficiency with variable AU application scenarios and sharing selections. All the results are normalized to ALL-AU under chatbot scenario. AUM outperforms SOTA sharing baselines by 4.7%.

按所给裁切图复现，画布为 2176 × 287 px。最终渲染的 `ink_iou` 为 **0.9734**，`mae` 为 **3.78**。

## 适用原文场景 (When to Use)

当段落同时讨论“新策略平均能提高多少能效”和“哪些共运行负载能从共享中获益”时，可用此图。读者先在同一场景内比较四根柱，再沿相同的场景标签跨负载比较。例如，Compute 和 OLAP 的 cc 场景分别标出了 15.3% 和 1.6% 的增益，具体呈现了原文所说的内存密集型负载收益有限。

## 原文语义 → 视觉元素映射表 (Text-to-Visual Mapping)

| 原文概念 | 图中如何读出 | 绘图入口 |
|---|---|---|
| CPU 每瓦性能，以 chatbot 场景的 ALL-AU 为基准 | 纵轴的 1 表示基准能效，可见柱体从 0.9 刻度向上延伸 | `axes()`、`LAYOUT`、`TOPS` |
| 后台共运行应用与 LLM 服务场景 | 下层标签区分 Compute、OLAP、SPECjbb，每区按 cb、cc、sm 排列 | `GROUPS`、`SCENARIOS`、`bars()` |
| AU 策略间的比较 | 同一场景内依次使用橙色横纹、蓝色菱格、绿色方格和黄色点纹，黄色表示 AUM | `SERIES`、`PALETTE`、`swatch()` |
| cc 场景中两种负载的增益差异 | 两处红色虚线配斜体百分数，将注意力引向组内比较 | `annotations()` |
| 跨场景的总体表现 | 右侧 Avg. 单列显示四种策略的平均归一化能效，其中 AUM 为 1.14。图注另给出相对先进共享基线的平均提升 4.7% | `AVERAGES`、`bars()` |

## 可迁移改造点 (Adaptation Guide)

- 用 `GROUPS`、`SCENARIOS` 和 `SERIES` 配置实验层次，按相同顺序填入每簇的 `TOPS`，最后一簇留给均值。新数据可用 `y = baseline - (value - 0.9) * value_scale` 换算柱顶位置。
- 更新 `AVERAGES` 并将 `annotations()` 的箭头和百分数移至对应比较。相对提升宜用原始测量值计算，图中均值标签已四舍五入。
- 通过 `LAYOUT` 调整画布、组距、柱宽和纵轴比例，通过 `FONTS`、`LABEL_METRICS` 调整字形。本例用 `crop_top` 保留原图上缘裁切，`TOPS` 中的 `None` 表示柱顶在裁切范围外，未据此推算其精确能效。

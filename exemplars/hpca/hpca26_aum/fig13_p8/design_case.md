# 分阶段资源敏感性曲线 · Phase-specific resource sensitivity

**论文**　*AUM: Unleashing the Efficiency Potential of Shared Processors with Accelerator Units for LLM Serving*，HPCA 2026，Fig. 13。

**Caption**　“Fig. 13: AU application with different usages varies with last-level cache (LLC) resource allocation. All the results are normalized to performance with all LLC ways.”

**复刻验证**　2178 × 772 px，包含图例、两幅折线图及裁切范围内的右栏正文。整幅图的 ink_iou 为 **0.9433**，MAE 为 **2.01**。

## 适用原文场景 · When to use

当段落讨论同一种资源限制如何影响不同执行阶段时，可沿用这一对齐的双面板结构。例如，LLC 路数较少时，GenC 的归一化首 token 延迟明显升高，而解码阶段的每 token 延迟仍接近全路数基准。读者可在同一横坐标比较各组，也可沿单条曲线判断增加资源的收益何时减弱。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中的编码 | Python 入口 |
|---|---|---|
| 分配给 AU 应用的 LLC 路数 | 两幅图均从左到右列出 1–16 路 | `X_TITLE`、`panel()` |
| 相对全部 LLC 路数的性能 | 延迟比值以 1.0 为基准，大于 1 表示耗时增加 | `PANELS` 中的 `series`、`ticks` |
| Prefill 对缓存分配敏感 | 上图绘制 TTFT，蓝色方块随路数增加而下降；红色双向箭头保留原图的 ~80% 标注 | `PANELS["prefill"]`、`double_arrow()` |
| Decode 对缓存分配不敏感 | 下图绘制 TPOT，纵轴缩至 0.9–1.2，曲线仍聚集在 1.0 附近；原图标注 <5% | `PANELS["decode"]` |
| GenA、GenB、GenC 三组观测 | 两个面板共享绿圆、黄菱形和蓝方块图例，黑线连接同组样本 | `PALETTE`、`marker()`、`legend()` |

## 可迁移改造点 · Adaptation guide

1. 把新实验的各阶段延迟除以各自的基准延迟，再替换 `PANELS` 的 `series`。此复刻的数值由印刷图中的标记中心换算，仅用于还原图形。原图可见的 GenA、GenB 各有 15 个标记，GenC 有 16 个。
2. 按新指标设置 `ticks`、`ylabel` 和 `box`。保留清晰的纵轴刻度，尤其在两个阶段使用不同量程时。按新数据重算百分比，并更新 `statement`、`percent` 和 `arrow`。
3. 更换实验组时同步调整 `PALETTE`、`marker()` 和 `legend()`。独立发表图表时，可省略 `main()` 中的 `column(svg)` 调用，并在 `LAYOUT` 中收紧画布宽度；右栏仅用于还原所给页面裁片。

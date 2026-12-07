# 带宽–容量权衡散点图 · Bandwidth–capacity trade-off plot

**论文来源**　*Oaken: Fast and Efficient LLM Serving with Online-Offline Hybrid KV Cache Quantization*，ISCA 2025，Figure 1。

**Original caption**　“Figure 1: Existing solutions for LLM inference serving systems plotted on the bandwidth-capacity trade-off space. The ‘effective bandwidth’ and ‘effective capacity’ represent the scale of data that can be transmitted to/from and stored on memory, respectively. We also delineate their corresponding throughput (i.e., tokens/sec) using the colors presented on a 1D heatmap on the right side.”

**复刻指标**　991 × 533 px，ink_iou = 0.9159，mae = 2.53（RGB 通道取值范围 0–255）。

## 适用原文场景 · When to Use

当论文要解释“不同系统如何取舍两种资源，这种取舍又带来怎样的服务性能”时，可用这种图同时呈现三者。本文中，LPU 与 AttAcc 分处左上和右下，分别偏向有效容量和有效带宽。读者再看 Oaken 星标的位置和颜色，就能将其资源组合与论文报告的高吞吐量联系起来。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图实现 |
|---|---|---|
| 内存可传输的数据规模、可存储的数据规模 | 横轴向右表示更高有效带宽，纵轴向上表示更大有效容量 | 每个系统在 `SYSTEMS` 中的 `cx, cy` 给出标记中心。SVG 的 y 坐标向下增大 |
| 专用加速器、GPU、量化 GPU、PIM/PNM | 依次用菱形、圆、三角形、方形表示；左上图例解释形状 | `LEGEND` 与 `marker()` 共用形状名称 |
| 推理吞吐量（tokens/sec） | 右侧色带沿箭头从蓝经绿变为橙；点的填色对应吞吐量，文字用相近色相标识系统 | `BAR_COLORS`、`draw_key()` 和 `PALETTE` |
| Oaken 联合使用混合 KV cache 量化与硬件支持 | 橙色星标标出联合方案的位置，大号名称使其易于定位 | `SYSTEMS` 中的 Oaken 记录和 `system-Oaken` 分组 |
| 与已有工作的比较 | 系统名旁保留编号引用，错开放置标签以便辨认密集区域 | `SYSTEMS` 分别指定标记位置、名称基线及引文位置 |

## 可迁移改造点 · Adaptation Guide

1. **替换比较对象。** 在 `SYSTEMS` 中更新系统名称、类别、坐标和引用编号。原图坐标轴没有数字标签，此处保存的是测得的画布位置。迁移到定量实验时，先用新实验的轴范围和尺度将测量值转换为坐标。
2. **更新性能颜色。** 按新数据的吞吐量范围设定 `BAR_COLORS`，在 `PALETTE` 中更新点色与标签色。变更架构分类时同步修改 `LEGEND`。
3. **调整版面。** 在 `LAYOUT` 设置绘图区、图例、刻度及色带，在 `draw_frame()` 调整斜向参考线。新标签通过 `label()` 的字号和宽度参数排版。`TEXT_METRICS` 保存原标签在替代字体下的字距微调。

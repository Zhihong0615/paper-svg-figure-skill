# 资源–间隔权衡与交叉点图 / Resource–interval crossover plot

**论文来源**　*Design Rules for Extreme-Edge Scientific Computing on AI Engines*，FPL 2026，图 3，第 4 页。

> Fig. 3. Micro-benchmarking to understand resource–latency trade-off. Each colored line represents one layer shape on PL; each point on a colored line corresponds to a different reuse factor. Larger reuse factor (top-left) results in less resource usage and higher interval (weaker performance). The black points on colored lines mark the AIE performance (y axis) and LARE value (x axis) of the corresponding layer. The blue region represents congested PL resource, where large reuse factor is required for PL deployment, and the AIE achieves better latency. The red region indicates resource-redundant PL, where spatial dataflow PL implementations provide better latency than AIE.

**复刻验证**　951 × 677 px，ink_iou = 0.9730，mae = 3.40。曲线坐标按原图读数重建。

## 适用原文场景 / When to Use

当段落讨论“给定资源预算，哪种实现能达到更短的处理间隔”时，可用此图同时呈现参数扫描和等性能点。本文逐个改变全连接层的复用因子，测量 PL 的资源占用和间隔，再求出匹配单个 AIE tile 性能所需的 PL 资源量。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中的读法 | 对应代码 |
|---|---|---|
| 资源与间隔 | 横轴为关键 PL 资源使用率（%），纵轴为对数刻度的间隔（ns） | `project()`、`axes()` |
| 六种层形状 | 每种形状对应一条固定颜色的折线 | `SERIES`、`PALETTE` |
| 复用因子扫描 | 圆、方、上三角、菱形、下三角依次编码 1、4、8、16、32；高复用点位于曲线左上方 | `REUSE`、`marker()` |
| 匹配 AIE 性能的条件 | 黑色 × 的纵坐标给出 AIE 间隔，横坐标给出 LARE | `CROSSOVERS`、`cross()` |
| LARE 随层形状非单调变化 | 从低到高读取黑色虚线，交叉点先向右、再向左折返 | `lare-crossovers` |
| 资源预算影响部署选择 | 蓝区表示 PL 资源紧张时 AIE 更优，浅红区表示资源充足时 PL 更优 | `preference-regions`、`legends()` |

## 可迁移改造点 / Adaptation Guide

1. 用新实验的（资源百分比，间隔 ns）替换 `SERIES`。每组按 `REUSE` 顺序排列，在 `PALETTE` 中为新层形状指定颜色。
2. 在各条 PL 曲线上求与对应 AIE 间隔相等的点，按间隔升序填入 `CROSSOVERS`。保留横坐标的折返，虚线和区域边界会一同更新。
3. 通过 `LAYOUT` 调整坐标变换和图例框；量程或单位变化时同步修改 `axes()` 的刻度与标题。通过 `FONTS` 调整文字层级。

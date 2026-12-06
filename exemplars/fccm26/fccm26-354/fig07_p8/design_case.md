# 多算法求解时间散点图 · Solver runtime versus problem size

**原型**　同一坐标系中的多系列散点与拟合线，用于比较算法的规模扩展性。  
**论文**　*The Optimal, The Fast, and The Hybrid: Automatic Placement and Routing for AIE Arrays*, FCCM 2026，图 7，第 8 页。  
**Caption**　“Fig. 7. Placement time vs. netlist size (number of logical cores + number of nets) of the benchmarks that complete within a 1 hour timeout.”

**复刻验证**　1006 × 700 px，ink_iou = 0.9505，mae = 0.48。

## 适用原文场景 · When to use

当论文讨论“随着问题规模增大，哪些求解器还能在给定时限内完成”时，可用散点展示各基准的实际耗时，用趋势线概括增长速度。本例中，MILP 的橙线快速升高，SA + MILP 的蓝绿色点密集分布在 3600 秒附近。LSMO 的绿星显示，相近规模的实例也可能有很不同的求解时间。

## 原文语义 → 视觉元素 · Text-to-visual mapping

| 原文概念 | 视觉编码 | Python 入口 |
|---|---|---|
| 网表规模等于逻辑核数与网络数之和 | 横轴 Netlist Size，线性刻度 | `project`、`axes` |
| 基准在一小时求解时限内的放置耗时 | 每个观测点的纵坐标以秒计；同一规模可有多个点 | `OBSERVATIONS` |
| AMD Placer、三种 SA 变体、LSMO、MILP | 六种颜色配合圆、正三角、倒三角、星形与方形；两种正三角以颜色区分 | `SERIES`、`PALETTE`、`marker_defs` |
| 各算法对规模的敏感程度 | 同色拟合线；图例第二行标出对应的 R² | `FIT_VERTICES`、`SERIES`、`legend` |

## 可迁移改造点 · Adaptation guide

- 替换 `OBSERVATIONS` 中各系列的规模与耗时。此复本保留论文矢量图中的绘制坐标，包括少量非整数横坐标；迁移时优先使用新实验的原始数据。
- 按新数据拟合曲线，将采样坐标写入 `FIT_VERTICES`，并同步更新 `SERIES` 的 R²、方法名称、符号及图例列位置。
- 通过 `LAYOUT` 调整轴域、图框和画布，通过 `axes` 更新刻度间隔及单位。更改超时阈值或样本筛选规则时，在图注中注明。

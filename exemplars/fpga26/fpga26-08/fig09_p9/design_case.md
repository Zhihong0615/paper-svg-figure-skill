# 带明细表的双面板基准归一化散点图 / Baseline-normalized benchmark comparison

**来源**　*Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS*，FPGA ’26。参考裁图将 Table 2 的测量结果与 Figure 9 的两个散点图上下排列。

**Figure 9 caption**（整理变量空格）

> Comparison with LSQ. The graphs plot execution time versus resources for all benchmarks, relative to the LSQ solution (where available, with optimal sizing [27]). The data marked with circles uses the best value for *N*, and the data marked with squares corresponds to *N* = 0 (i.e., simple sequentialization). When the best *N* is 0, a square is used. The larger black points are the geometric means of each data series. Our best-*N* solution is always Pareto-optimal with respect to LSQ solutions.

**复刻指标**　2136 × 1384 px，ink_iou = 0.9180，mae = 4.30，94.70% 的像素各通道误差均在 15 以内。

## 适用原文场景 / When to Use

当论文逐项报告多个工作负载的延迟与资源占用，并讨论参数调优能否改善二者的权衡时，可采用此结构。表格保留绝对量及单位，散点图把每个工作负载各自的基准移到同一点。读者能直接检查 Pareto 主张，例如右图中 gaussian 的执行时间约为 LSQ 的 79%，切片数约为 118%，两者体现了明确的取舍。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 入口 |
|---|---|---|
| LSQ 队列尺寸与最优参数 N | 每行先列 benchmark、(load queue, store queue) 和 Best N | DATA、table() |
| 运行时间与硬件代价 | 按周期数、时钟周期、执行时间、Slices、LUTs、FFs 分栏，交替灰底跨越同一组子列 | GROUPS、column-bands |
| 相对各自的 LSQ 实现 | 横轴为切片数比，纵轴为执行时间比；黑三角固定在 (100%, 100%) | ratio()、plot() |
| 顺序化和最佳参数配置 | 左图全部用方块；右图用圆形表示最佳非零 N，最佳 N 为零时沿用方块；同一 benchmark 跨图同色 | plot() 内的 symbol()、PALETTE |
| 个别顺序化配置耗时很高 | 共享断轴保留约 595% 的 histogram 点，主图区仍能分辨靠近 100% 的样本 | LAYOUT、plot() 内的 Y() |
| 跨 benchmark 的总体表现 | GeoMean 末行与较大的黑色方块、圆点对应 | MEAN、mean_point() |

## 可迁移改造点 / Adaptation Guide

1. 将新实验按 Best、N=0、LSQ 的列顺序写入 DATA，重新计算 MEAN，并同步更新表中显示的比值。散点坐标由原始测量列计算。原图 bicg 行时间与切片的两个百分比按原位保留，核算时应使用相应的绝对量。
2. 修改比较指标时，同步调整 GROUPS、指标列索引和轴标题。若新数据跨越断轴区间，应重新选择 plot() 中的显示范围与 LAYOUT 中的尺度，确保每个样本可见。
3. 增减工作负载时，调整 PALETTE 的系列色、图例框高以及汇总行和下方图表的位置。LAYOUT 控制列边界、行距和两个面板的原点，FONTS 控制表格与坐标轴字体。

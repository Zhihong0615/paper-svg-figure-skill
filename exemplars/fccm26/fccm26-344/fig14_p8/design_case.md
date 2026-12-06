# 分组加速比散点图 · Grouped speedup plot

**论文来源**　*NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*，FCCM 2026，图 14，第 8 页。

**Figure caption**

> Fig. 14: Scalability comparison of NetCilk against state-of- the-art multi-FPGA frameworks. Each data point represents the speedup for a specific application or the geometric mean across several workloads (such as graphs), extracted from original literature [6], [17], [18] or measured by us. NetCilk demonstrates scaling efficiency competitive with or superior to existing solutions as system size increases.

**复刻指标**　995 × 501 px，ink_iou = 0.8995，mae = 0.74。图中点位由参考图估读。

## 适用原文场景 · When to Use

适合比较多个系统在若干硬件规模下的扩展效率，尤其是各论文测试的应用和规模有所差异时。读者可以在同一 FPGA 数量下比较各系列的高度，也可以沿同一颜色观察规模增加时的加速比变化。这里的实验平台和负载各异，因此论文将结果用于判断扩展效率的大致水平。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | draw.py 中的实现 |
|---|---|---|
| 2、3、4、8 块 FPGA | 横轴按配置等距分组，组内按系列略微错开 | CATEGORIES、x_at、SERIES 的 offset |
| 每个应用的加速比，或多个工作负载加速比的几何平均 | 每个报告值画一个独立标记；纵轴每上升相同距离，加速比翻倍 | SERIES 的观测值、y_at、Y_TICKS |
| 三种文献对照方案 | 蓝、红、绿短横线分别标识 De Haro Ruiz、Nepomuceno 和 TAPA-CS | PALETTE、SERIES 的 dash |
| NetCilk 的 FPGA 实测与周期精确仿真 | 同用叉号表明属于 NetCilk，以金色和浅蓝色区分两种测量方式 | fpga、simulation 系列及 marker 的 cross 分支 |

## 可迁移改造点 · Adaptation Guide

1. 将新论文的硬件配置写入 CATEGORIES，在 SERIES 中按“系列 → 配置 → 观测值列表”录入数据。仅录入论文报告的组合，缺少的组合自然留白。
2. 按指标范围调整 Y_TICKS 和 LAYOUT 中的 unit_y、octave。y_at 使用以 2 为底的对数变换，输入需为正数。
3. 在 PALETTE 和 SERIES 中更新颜色、标记与图例名称。较长的名称可配合 LAYOUT 的 legend 调宽图例框。轴标题在 axes 中修改，字体与字号在 FONTS 中调整。

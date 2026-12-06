# 人工布局基准下的分组柱状图 / Baseline-normalized grouped bars

**出处 / Source**　*The Optimal, The Fast, and The Hybrid: Automatic Placement and Routing for AIE Arrays*，FCCM 2026，第 8 页，图 8。

**图注 / Caption**　“Fig. 8. QoR of the SA + BBCG and LSMO placement algorithms, normalized to manual placement (averaged over 194 common-passing cases)”

**复刻结果 / Fidelity**　993 × 504 px，ink_iou = 0.9750，mae = 1.14。

## 适用原文场景 / When to Use

当段落在同一批样例上比较多种方法，且各指标单位不同时，可将每项指标归一化到同一参考方法。读者可以直接比较算法在各指标上的取舍。例如，SA + BBCG 的 NPU 运行时间比人工布局高 7%，同时总布线长度低 8%。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文语义 | 视觉编码与读法 |
|---|---|
| 三种流程均通过的 194 个样例 | 柱高表示在共同样例集上汇总的结果。图注说明样本范围，横轴的七组对应七项指标。 |
| 人工布局作为参考 | 每组左侧的蓝柱均为 1，与纵轴的 1.00 网格线对齐。 |
| 两种自动布局方法 | 中间橙柱代表 SA + BBCG，右侧绿柱代表 LSMO。各组顺序与顶部图例一致。 |
| NPU 运行时间接近人工布局，总布线长度下降 | 前两组的柱顶数字给出运行时间比值 1.07、1.1 和总布线长度比值 0.92、0.93。 |
| 更多网络使用共享内存 | 第三组两根算法柱均为 1.08，第四组使用 AXI Stream 的网络数均为 0.94。解读增减时须结合指标含义。 |
| 缓冲区用量变化较小 | 总用量一组为 1、0.99、0.99，每个计算 tile 的平均用量一组均标为 1。竖排数值保留原图显示精度。 |

## 可迁移改造点 / Adaptation Guide

- 在 `CATEGORIES` 中替换指标、换行位置和归一化值。每行数值按 `SERIES` 排列，参考方法取 1。
- 用 `SERIES` 和 `PALETTE` 统一控制方法名与颜色。方法数变化时，同时调整 `LAYOUT["swatches"]`、图例宽度和柱宽比例。
- 用 `LAYOUT` 中的 `first_center`、`pitch` 调整组间距，用 `ymax`、`tick_step` 配置纵轴，为柱顶标签留出空间。`FONTS` 与 `leading` 控制多行标签的字号和行距。

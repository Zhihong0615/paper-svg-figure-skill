# 单滤波器卷积的映射对照图 · Conv1D mapping comparison

**论文来源**　*PolyCIM: Improving Data Reuse in Digital CIM Accelerators with Polyhedral-Based Compilation*，ICCAD 2026，Figure 1。

**原图图注**　“Figure 1: Differences between im2col and PolyCIM mapping on CIM, illustrated using an example of a Conv1D operator.”

**复刻指标**　1040 × 1096 px，ink_iou = 0.9618，mae = 2.64。

## 适用原文场景 · When to use

当论文用一个小算子解释映射方式为什么影响硬件利用率时，可用此图把循环下标、分块和阵列占用联系起来。本例中，每个输入只有一个滤波器可映射。Im2col 激活整个 CIM 阵列，却只有一列承担有效计算。左右并列展示同一组运算，读者可以沿着一个输入的颜色，检查变换后哪些运算能共享它。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 读者如何从图中辨认 | 绘图入口 |
|---|---|---|
| 单滤波器 Conv1D | 红框选中乘积，箭头将循环体对应到迭代空间中的一个圆点 | `overview()` |
| 同一输入可用于多次乘加 | 在圆点阵中沿等 `j+k` 的对角线移动，颜色相同。两侧沿用同一套颜色 | `lattice()`、`INPUTS` |
| Im2col 的轴对齐分块 | 四条灰带各含三个实例。下方两个映射示例均仅有第一列填色，其余列用淡虚线表示 | `iteration_panel()`、`OCCUPANCY["im2col"]` |
| PolyCIM 暴露非轴向复用 | 两个浅蓝三角分区取代四条灰带。紫色箭头标出输入复用方向，橙色箭头标出输出复用方向 | `iteration_panel()` |
| 分块如何落到阵列上 | 编号关联分区和下方的 tile。彩色输入三角形与阶梯状权重单元逐行对应，可数出每行占用的列数 | `mapping_panel()`、`matrix()`、`OCCUPANCY["polycim"]` |

## 可迁移改造点 · Adaptation guide

- **更换算子。** 在 `overview()` 中替换循环边界、输入下标和高亮乘积，再按新下标关系调整 `lattice()` 的行列与着色规则。
- **更换分块。** 在 `iteration_panel()` 中调整分区边界、方向箭头与编号，并同步修改 `mapping_panel()` 中每个 tile 的输入序列。
- **更换阵列。** 在 `OCCUPANCY` 中用输入索引标记已用单元，用 `None` 标记空单元。若更改阵列维度，同时更新 `matrix()` 的行列范围及 `LAYOUT` 中的单元尺寸、间距和外框。
- **维持跨图对应。** 将同一输入在 `INPUTS` 和 `CELL_COLORS` 中放到相同索引，以便圆点、三角形与浅色权重单元能够互相追踪。

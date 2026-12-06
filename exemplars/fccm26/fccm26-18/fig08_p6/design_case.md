# 同一输入下的查表路径对照 · LUT dataflow comparison

**论文来源**　*LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs*，FCCM 2026，图 8，第 6 页。

**Original caption**

> Fig. 8. (a) Partial sum with 1D lookup tables requires more memory capacity to store the tables and longer latency to access data for accumulation. (b) Partial sum in 2D-PSum needs smaller memory and fewer memory ports to have high parallelism in accumulation.

**复刻指标**　1016 × 526 px，ink IoU **0.9309**，MAE **3.42**（RGB，0–255）。91.65% 的像素在三个通道上的绝对误差均 ≤ 15。

## 适用原文场景 · When to use

当论文解释存储布局如何影响并行度时，用同一个输入索引走完两条数据路径。此例固定输入质心索引 2 和六个输出位置，让读者看到上图受限于存储端口、分两拍取数的位置，以及下图一次读行后复用三个点积值的位置。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| BPCSU 输出最近质心的索引 | 两幅图都从蓝色 BPCSU 框进入 FIFO；红框选中 2，折线将其送往查表单元 | `fifo()` |
| 每个输出位置各访问一张 1D LUT，端口受限 | 六张窄表各有四行；红框和金框分别圈出三张表的第 2 号行，经两条路径输出两组三格结果 | `naive()`、`TABLES` |
| 二维表项是激活质心与权重质心的点积 | 行标 0–3 对应输入质心，列标 0–2 对应权重质心；选中的一行复制到同色行寄存器 | `optimized()` 中的 `centroid-matrix` 和 `lut-row-register` |
| 用预取的权重索引展开点积 | 索引序列 1、0、1、2、1、0 复用三个寄存器值；蓝实线指示选择关系，红虚线连到六个输出槽 | `WEIGHT_INDICES`、`weight-index-expansion` |
| 与上一级引擎的部分和累加 | 两幅图沿用同一组六格配色，⊕ 表示逐位置加法 | `PREVIOUS_SUM`、`plus()` |
| 内存需求和访问延迟下降 | 上下两幅分别用红色、绿色结论文字配合表情符号 | `verdict()` |

## 可迁移改造点 · Adaptation guide

- **更换数据实例**　按列编辑 `TABLES`。修改 `WEIGHT_INDICES` 可改变输出顺序，并自动更新展开结果的颜色及连线。若改变组长，应同步调整 `PREVIOUS_SUM` 的长度。
- **更换访问方案**　在 `naive()` 中修改每拍读取的列数、选框跨度和路由。若改选另一行，应同步修改 `fifo()` 的选中值、两幅图的选框位置，以及取行表达式中的索引。
- **调整版式**　用 `LAYOUT` 修改画布、格宽、表间距与寄存器原点。维度变化时，重新布置外围连线和标题。用 `PALETTE`、`BORDERS` 和 `FONTS` 调整色彩与字体。

# 从表示定理到 FPGA 查表推理 · Theorem-to-hardware pipeline

**来源 / Source**　Duc Hoang、Aarush Gupta、Philip Harris，*KANELÉ: Kolmogorov-Arnold Networks for Efficient LUT-based Evaluation*，FPGA ’26，图 1。

**原图注 / Caption**　“Figure 1: From the Kolmogorov-Arnold Representation Theorem to efficient KAN FPGA inference.”

**复刻指标 / Fidelity**　2129 × 1161 px，ink IoU **0.9170**，MAE **2.53**（RGB 通道范围 0–255）。标题和正文用已安装字体近似原版字形。

## 适用原文场景 / When to Use

当段落需要解释一个数学分解如何落实到硬件算子时，可并列展示公式、可学习计算图、压缩后的图和硬件实现。本例的论点是，KAN 在边上学习一元样条，在节点处求和。固定输入域允许将保留的边函数量化并映射到查找表。读者可以沿同一条边追踪这三种表示。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中读法 | 对应绘图结构 |
|---|---|---|
| 多元函数可由一元函数与加法组合表示 | 左栏以虚线框突出定理陈述，下方给出嵌套求和式及函数域 | `theorem`、`TEXT_RUNS`、`PARENTHESES` |
| 边上学习激活，节点处求和 | 方块内的曲线代表边函数，圆圈内的加号表示汇聚 | `TILES`、`SPLINES`、`junction()` |
| 固定域上的样条可量化，冗余连接可剪枝 | 橙点标出离散函数值；对照第二栏，第三栏少了左输入通向右侧求和节点的支路 | `SAMPLES`、`DOTTED_CURVES`、`network()` 的 `quantized` 参数 |
| 保留的函数可直接映射到 LUT | 在相同支路上用红框标出选中的表项，沿连线仍可找到对应的求和节点 | `lookup()`、`down_arrow()`、`network_nodes()` |

## 可迁移改造点 / Adaptation Guide

- **换论文与公式**　修改 `TEXT_RUNS` 中的内容、基线与字符原点，按公式层级分别设置上下标。`FONTS` 提供默认字体，`GLYPH_METRICS` 保存本次复刻所需的字形微调。
- **换网络与压缩方式**　同步修改 `KAN_EDGES`、`TILES`、`SPLINES` 及剪枝条件。用新数据更新 `SAMPLES` 和点线轨迹，在后两栏保留可逐边核对的连接关系。
- **换硬件表示**　在 `lookup()` 的 `banks` 中设置表宽、位置和选中项，替换 `PASTRY_DETAILS` 可更改表项图标。
- **调整版式**　用 `LAYOUT` 设置画布、面板起点、方块尺寸与线宽，按新间距同步平移内容和过渡箭头。`PALETTE` 控制采样点、选中表项及栏间箭头的颜色。

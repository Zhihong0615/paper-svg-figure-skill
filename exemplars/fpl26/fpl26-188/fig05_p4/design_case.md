# 相邻位置事件压缩 / Adjacent-position event compression

**图式 / Archetype**　按组对齐的二值矩阵分解。每组输入对应一行共享事件和两行残余事件，列始终对应同一输入通道。

**论文 / Source**　*ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression*，FPL26，第 4 页。

**原图注 / Caption**　“Fig. 5: Implementation of adjacent-position event compression.”

**复现指标 / Fidelity**　1077 × 417 px，ink_iou = 0.9676，mae = 3.25。

## 适用原文场景 / When to Use

当段落声称“相邻位置的脉冲序列共享部分活跃通道，因此可以复用累加结果”时，可用这个图式展示一个能逐列核对的例子。读者可以把共享行与任一位置的残余行按位或，恢复该位置的输入，也可以直接数出节省的事件数。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码与读法 | Python 实现 |
|---|---|---|
| 按空间邻近性分组 | 左侧每行代表一个位置，八列代表八个通道。蓝框、绿框各包住相邻的两行，并在右侧标识对应结果。 | `INPUT`、`GROUPS`、`result_panel()` |
| 按位 AND 提取重合事件 | 右侧各组顶行使用红色网格，青色 1 表示该通道在组内所有输入行均活跃。 | `compressed()` 的 `common`、`matrix()` 的 `shared` 参数 |
| 保留位置独有的贡献 | 顶行下方按原顺序排列残余行，紫色 1 标明仍需单独处理的事件。全零行表示该位置的事件已全部计入共享行。 | `residual`、`PALETTE["event"]` |
| 缓存并复用共享部分和 | 红框内的 acc_ov 对应共享行，下面的 acc_ov 与 + W 表示从缓存的部分和继续累加独有贡献。 | `result_panel()` 中的运算标签 |
| 事件数由 14 降至 8 | 每组原有 7 个事件，分解后只需处理 3 个共享事件和 1 个残余事件。右下角用红色 (−6) 标出两组总节省量。 | `original`、`total` 及其差值 |

## 可迁移改造点 / Adaptation Guide

- **替换示例数据**　修改 `INPUT` 的四行二值序列。共享行、残余行和两侧计数会随之重算。
- **改变矩阵规模**　调整 `LAYOUT` 中的列边界、文字中心、行边界和基线。若每组位置数变化，同步调整 `main()` 中的分组切片及 `results` 面板高度。
- **沿用编码约定**　通过 `PALETTE` 和 `FONTS` 设置颜色与字体。换用其他共享计算时，在 `result_panel()` 中替换部分和与更新公式，并保留公式和对应行的对齐关系。

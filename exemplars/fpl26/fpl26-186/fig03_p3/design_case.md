# 硬件框图与阈值匹配实例 · Hardware block and threshold lookup

**论文来源**　*NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference*，FPL26，Fig. 3。

**图注**　“Fig. 3: Left: Block-level architecture of NL-DPE showing ReRAM crossbar and ACAM units. Right: An example trained decision-tree mapped to the ACAM unit.”

**复刻指标**　1055 × 554 px，ink_iou **0.9686**，mae **3.81**。

## 适用原文场景 · When to Use

当段落同时说明“计算发生在硬件的什么位置”和“一组输入如何产生输出”时，可采用这种构图。本文先介绍 ReRAM 交叉阵列完成向量–矩阵乘法并在模拟域累加，再解释 ACAM 如何用训练得到的阈值将模拟量映射为数字激活值。左侧框图定位器件，右侧用一组电压把阈值匹配过程展开。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 论文概念 | 图中编码 | 源码位置 |
|---|---|---|
| 交叉阵列计算与模拟累加 | Crossbar 与 Accumulation 上下相接，蓝色短线向下连接各列 | `architecture()` |
| 每个交叉阵列列对应一个 ACAM | 并排的 ACAM 与省略号表示重复单元，橙色虚框和蓝色虚线箭头引出放大示例 | `acam-bank` 分组 |
| 训练得到的决策阈值 | 树节点写出变量、比较符与阈值，实线绿框标出示例路径 | `NODES`、`BRANCHES` |
| 存入 ACAM 的行条件 | 列对应输入变量，行对应候选条件组合，X 表示该列无需约束 | `ROWS`、`lookup()` |
| 模拟输入与数字输出 | 蓝色箭头从下方送入电压。第一行三个条件均满足，勾号和绿色输出箭头标出 Y=1.2，另外两行以红叉标出 | `INPUTS`、`comparison-row-1` 至 `comparison-row-3` |

## 可迁移改造点 · Adaptation Guide

- **更换硬件。** 在 `architecture()` 中修改运算单元、缓冲器和列连接，将虚线引出箭头指向需要展开的器件。
- **更换实例。** 同步更新 `NODES`、`BRANCHES`、`ROWS` 和 `INPUTS`。原图第一行使用 V0 > 4.1、V1 ≤ 1.75、V2 ≤ 5.95，对输入 (7.45, 0.45, 3.25) 输出 1.2。若新实例命中另一行，需同步调整 `lookup()` 中的行高亮、勾叉与输出箭头。
- **调整版式。** 用 `LAYOUT` 设置画布、面板、列中心和各行纵坐标。增加行列时，同步扩展输入、匹配线和标签的位置。用 `PALETTE` 与 `FONTS` 调整颜色和字体。

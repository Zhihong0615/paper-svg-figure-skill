# 模型到 FPGA 的双分支工具流 / KAN-to-FPGA toolflow

**论文来源**　*KANELÉ: Kolmogorov-Arnold Networks for Efficient LUT-based Evaluation*，FPGA ’26，图 4，第 4 页。

**原图图注**　“Figure 4: Visualization of the KAN to FPGA implementation toolflow.”

**复现指标**　999 × 1329 px，ink_iou = 0.9974，mae = 3.10（RGB 取值范围 0–255）。

## 适用原文场景 / When to Use

当段落要解释「训练好的模型如何自动生成可验证、可部署的硬件」时，可采用此图式。论文从 PyTorch 检查点讲起，说明工具如何确定性地生成 RTL、存储器映像以及构建和仿真脚本。图中向上补充模型和数据的来源，中部用一个激活函数展示查找表转换，底部让读者分别追踪验证结果和部署产物。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图结构 |
|---|---|---|
| KAN 拓扑、训练配置与数据集 | 两张灰色折页表示配置，圆柱表示数据。拓扑先进入 PyTorch 模型生成，再与其他输入汇合 | `folder()`、`dataset` 图组、`workflow-arrows` |
| 量化感知训练与剪枝 | 粉色框内并列两幅网络。减少的连线表示剪枝，曲线上的橙点表示离散采样 | `network()`、`activation()` |
| 用 LUT 表示学习到的激活函数 | 橙色采样点标上二进制地址，右表把每个地址映射为输出字，展示存储器映像的内容 | `conversion()` 中的 `activation-plot` 与 `lookup-table` |
| 自动生成的 RTL 与脚本支持仿真和构建 | 左支从 xsim 测试平台到功能仿真结果，右支从 Vivado 综合、布局布线到比特流 | `simulation`、`results`、`synthesis`、`bitstream` 图组 |

## 可迁移改造点 / Adaptation Guide

- 在 `LABELS` 修改阶段名称与文字基线，在 `LAYOUT` 调整框的位置与尺寸。移动阶段时同步调整 `main()` 的箭头端点。
- 用 `network()` 中的 `tiles`、`origins` 和 `destinations` 修改网络连边，在 `CURVES` 与采样点数组中替换局部激活函数及其离散表示。
- 在 `conversion()` 同步更新 `samples` 的地址和表格的地址、输出字。改变位宽或地址数时，相应调整列宽和行数。
- 用 `PALETTE` 和 `FONTS` 统一替换配色与字族，保留输入、处理阶段和硬件阶段之间的视觉区分。

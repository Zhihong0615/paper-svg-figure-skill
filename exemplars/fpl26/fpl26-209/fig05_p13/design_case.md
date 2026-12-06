# 模型到 FPGA 的硬件实现流程 | Model-to-FPGA implementation workflow

**论文来源**　*ARMOR: Robust and Efficient CNN-Based SAR ATR through Model-Hardware Co-Design*，FPL 2026，图 5。  
**原图图注**　“Fig. 5. Overview of the hardware implementation workflow.”  
**复刻指标**　1685 × 687 px 完整裁图片段，ink_iou = 0.9125，mae = 3.60。

## 适用原文场景 | When to Use

当论文需要解释“选中的剪枝模型如何变成可部署的 FPGA 硬件”时，横向流程图可以同时交代输入、自动化步骤和交付物。ARMOR 将逐层通道尺寸用于配置模板，再导出模型参数。将这两个步骤圈在一起，读者能直接看出自动生成流程的范围，以及它与后续硬件综合的衔接位置。

## 原文语义 → 视觉元素映射表 | Text-to-Visual Mapping

| 论文概念 | 视觉编码 | 对应代码 |
|---|---|---|
| 选定 Pareto 最优剪枝模型，并复用 HLS 模板 | 两个淡黄色输入分别从左侧、上方送入配置节点 | `selected-model`、`hls-templates`、`EDGES` |
| 按各层通道尺寸更新模板，再提取权重、偏置、量化尺度及零点 | 两个顺序相连的淡紫色节点，共用紫色虚线边框 | `template-configuration`、`export-parameters`、`automated-flow-frame` |
| 从设计描述生成可部署的比特流 | HLS 综合、逻辑综合及布局布线从左向右排列，末端黄色框标出 Bitstream | `hls-synthesis`、`logic-synthesis`、`bitstream` |
| 硬件平台接收部署产物和运行时输入 | Bitstream 与 Input Data 使用独立箭头进入同一平台，双向箭头连接 FPGA 与主处理器 | `EDGES`、`platform-frame`、`chips()` |

## 可迁移改造点 | Adaptation Guide

- 在 `NODES` 中设置输入、处理步骤和交付物的尺寸与位置，再用 `EDGES` 指定依赖方向。在 `frames()` 中调整虚线边界，使其只包围论文声称自动完成的步骤。
- 在 `TEXT_RUNS` 中更新标签、基线和字距。`PALETTE` 与 `FONTS` 控制配色和字体。`engineer()`、`chips()` 可替换为新系统的使用者与平台图标。
- 原裁图上方包含相邻正文的资源估算公式。单独复用流程图时可取 SVG 的 `hardware-workflow` 组，并按该组边界调整画布。

# 模型与硬件协同设计流程图 · Model–hardware co-design workflow

**论文来源**　*ARMOR: Robust and Efficient CNN-Based SAR ATR through Model-Hardware Co-Design*，FPL 2026，图 1。  
**原图题注**　“Fig. 1. Overview of the proposed framework.”  
**复刻指标**　1651 × 586 px，ink_iou = 0.9711，mae = 3.92（RGB 通道范围 0–255）。

## 适用原文场景 · When to Use

当方法段同时交代用户输入、模型优化和目标硬件实现时，可沿水平方向画出从训练到部署的主流程。ARMOR 的关键依赖是双向的。剪枝产生的层形状进入硬件性能模型，延迟与资源估计又反馈给剪枝。将性能模型放在压缩模块和硬件设计之间，读者可以沿箭头追踪这两种信息。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中的视觉编码 | 对应绘图组件 |
|---|---|---|
| PyTorch CNN、SAR 数据集、硬件优化目标、目标 FPGA 元数据 | 蓝色虚线将输入送至使用它们的模块。顶部元数据连线从平台折返至压缩模块 | `framework-inputs`、`arrow(..., dashed=True)` |
| 对抗鲁棒性训练 | 浅青色训练区内嵌白色 Adversarial Training 节点，蓝色实线向剪枝传递训练结果 | `training-panel`、`training-processes` |
| 结构化剪枝、选择与量化 | 蓝色面板内纵向排列操作，淡黄色圆角框标记候选模型和选定模型 | `compression-processes`、`PALETTE['model']` |
| 硬件开销影响模型优化 | 紫色面板分列延迟和资源估计，两路反馈合流并指回剪枝 | `performance-processes`、`workflow` |
| 选定模型驱动 HLS 实现 | 虚线标注展开模型结构、层尺寸、权重和精度，生成流程将模型连到参数化模板 | `selected-model-details`、`generation-panel`、`implementation-processes` |
| FPGA 部署及数据存储 | 绿色输出箭头进入灰色平台，芯片图形和双向箭头展示 FPGA、主机与存储器的关系 | `output()`、`chip()`、`fpga-platform` |

## 可迁移改造点 · Adaptation Guide

- 在 `LAYOUT` 中调整画布和阶段面板的位置、尺寸，在 `build()` 的 `shapes` 表中增删圆角节点。移动节点时同步更新 `arrow()` 折线路径的端点与转角。
- 在 `LABELS` 中替换术语。每行记录指定起点、基线、字号、横向缩放、字体、字重和字形位置。换文案时将最后一项设为 `None`，即可使用字体自身的间距。
- 用 `PALETTE` 统一调整阶段底色与模型产物色。迁移到其他平台时，可替换 `fpga-platform` 组中的芯片与存储节点，并在 `legend-symbols` 中同步更新有变化的编码。

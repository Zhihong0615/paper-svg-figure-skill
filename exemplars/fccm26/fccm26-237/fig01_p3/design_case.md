# 主机–FPGA 分层架构图 / Host–FPGA architecture with decoupled engines

**来源 / Source**　GraphLeap: Decoupling Graph Construction and Convolution for Vision GNN Acceleration on FPGA，FCCM 2026，Fig. 1。

**原图注 / Caption**　“Fig. 1: Overall architecture of GraphLeap, featuring the Graph Construction Engine and Feature Update Engine and preprocessing and postprocessing modules.”

**复现指标 / Fidelity**　924 × 790 px，ink_iou = 0.9914，mae = 1.10。

## 适用原文场景 / When to Use

当架构段落解释一种算法如何分配到多个硬件引擎，并展开其中一个引擎的处理顺序时，可用这种图式。GraphLeap 将构图与卷积解耦。读者可先看 FPGA 内两个并列的蓝色引擎，再沿下方引擎中的黑色箭头读取特征更新顺序。右侧存储列交代计算单元与存储器的位置关系。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 语义与依据 | 原图编码 | draw.py 中的对应元素 |
|---|---|---|
| 标题中的 FPGA 加速及原图所示主机接口 | 上方主机框、下方 FPGA 框，以 PCIe 双向箭头连接 | `host-system`、`fpga-platform`、`pcie-link` 分组 |
| 标题中的构图与卷积解耦，图注中的两类引擎 | 同一虚线计算边界内，上下排列两个同色引擎，卷积位于特征更新引擎内部 | `LAYOUT["compute"]`、`construction`、`update` |
| 原图展开的特征更新流程 | Gather → Graph Convolution → FFN；三个橙色模块按处理顺序排列 | `MODULES` 列表及 `module-flow` 分组 |
| 原图所示片上缓冲、HBM 与主机 DDR | 绿色竖框分别位于计算边界内外；双向箭头标示 HBM 接口 | `buffers`、`hbm`、`bus()` |

所给上下文仅含标题与图注。图注提及预处理和后处理，但图中未单独标出这两个阶段，表中模块名称沿用原图标签。

## 可迁移改造点 / Adaptation Guide

- 用 `LAYOUT` 调整画布、包含边界和功能块尺寸。移动存储列时，同步修改 `build()` 中对应的文字坐标及 `bus()` 端点。
- 用 `MODULES` 更换流水级名称、换行、基线及框宽。列表顺序控制级间连线；保留水平间距即可显示箭头。
- 用 `PALETTE` 统一修改计算、存储、流水级的填色与边色，用 `FONTS` 调整标题、引擎和模块标签的层级。

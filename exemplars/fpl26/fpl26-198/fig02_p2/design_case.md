# 模型推理流程与单层展开图 · Model pipeline with a layer detail

**论文 / Source**　*DGNNFlow: A Streaming Dataflow Architecture for Real-Time Edge-based Dynamic GNN Inference in HL-LHC Trigger Systems*，FPL 2026。

**图注 / Caption**　“Fig. 2. The L1DeepMETv2 model architecture”

**复现指标 / Fidelity**　1079 × 504 px，ink_iou = 0.9749，mae = 2.55（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当模型评估段落先概括处理阶段，再解释某一层内部的数据流时，可采用这一图式。给定原文明确提到三个主要阶段，并从归一化讲起。图中另设独立的 Input 框呈现输入样例，后面三个框依次呈现输入处理、GNN 和输出。将残差支路放在下方，读者可沿上排读完整个推理过程，再查看单层的计算细节。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

给定段落止于 “normalizing and”。下表中的具体算子名称与连接关系取自图 2。

| 概念 | 视觉编码 | Python 结构 |
|---|---|---|
| 图结构输入 | 蓝色圆点表示节点，黑色无向线表示邻接关系 | `LAYOUT["nodes"]`、`LAYOUT["edges"]` |
| 输入处理的次序 | 同一框内依次放置归一化、嵌入、嵌入融合与预处理三个灰块，细箭头指示顺序 | `modules` 中属于 `processing` 的条目 |
| 分阶段推理与输出 | 空心箭头串起各框。两个串联的 GNN Layer 后接独立输出框中的 MLP | `panels`、`stage_arrows`、`modules` |
| 单层内部计算 | 两条虚线从第二个 GNN 层引至展开框。主路经过 EdgeConv 和 BatchNorm，上路经过 Skip Connection，两路在加号处汇合 | `detail_blocks`、`detail()` 内的折线与加法节点 |

## 可迁移改造点 / Adaptation Guide

- 改输入样例时，更新 `nodes` 的坐标和 `edges` 的节点索引。
- 改模型阶段时，调整 `panels` 的边界与标题，并在 `modules` 中设置算子名称、位置和分行。同步移动 `stage_arrows` 与 `overview()` 中的层间箭头端点。
- 展开另一层时，调整 `callout` 和 `detail_blocks`，再修改 `detail()` 中的引线起点与分支折点，使箭头与新的计算顺序一致。
- 通过 `PALETTE` 统一设置填色与描边，通过 `FONTS` 调整标题、算子名和加号的字形。

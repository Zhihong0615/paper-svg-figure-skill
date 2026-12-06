# 离线点积预计算与在线查表累加 / Precomputation and lookup for activation VQ

**论文来源**　*LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs*，FCCM 2026，第 3 页，图 3。

**图注**（采用上下文中第 3 页的完整引文）

> Fig. 3. Linear projection with activation VQ. Precomputed dot products between weight matrix and centroids are stored in the lookup tables.

**复现指标**　1080 × 614 px，ink_iou = 0.9694，mae = 2.66（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当段落解释如何通过激活向量量化加速线性投影时，读者需要把两个阶段连起来：哪些点积可以预先计算，以及推理时如何从输入子向量找到相应的点积并累加。将查找表置于分界线旁，两侧箭头即可同时说明表项的来源和用途。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应 SVG 组 |
|---|---|---|
| 激活向量量化中的质心 | 粉色训练矩阵按宽度 v 分块，向下的箭头指向黄色码本，行号区分候选质心 | training、codebook |
| 权重与质心的预计算点积 | 蓝色权重块和码本共同指向乘法符号，结果写入绿色查找表 | weights、operations、tables |
| 点积表的内容 | 示例权重 (1, 3) 与质心 (6, 2)、(4, 5) 的点积分别为 12、19，表中沿用质心行号 0、1 | weights、codebook、tables |
| 推理时选择表项 | 橙色激活矩阵通过红色折箭头连接码本，所选质心的行号定位绿色表项 | activation、operations |
| 线性投影输出 | 查得的部分点积沿箭头进入加法符号，在紫色缓冲区累加 | operations、buffer |

## 可迁移改造点 / Adaptation Guide

- 在 `LAYOUT` 中调整画布、矩阵外框、网格间距 `pitch` 和阶段分界线 `division`。移动面板时，同步平移 `build()` 中相应的网格、标签和箭头端点，它们使用画布坐标。
- 用 `grid()` 的列宽列表和行数表达新的子向量或码本结构，用 `brace()` 标明维度。替换权重和质心时，同步重算示例点积，使读者能直接核对表项。
- 修改 `PALETTE`、`FONTS` 可统一替换配色与字体。在 `step-annotations` 中调整编号和阶段说明，保留每步与数据流箭头的位置对应关系。

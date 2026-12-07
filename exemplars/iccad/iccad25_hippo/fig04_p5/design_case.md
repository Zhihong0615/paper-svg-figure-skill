# 分层功耗预测与特征传递 / Hierarchical power prediction

**论文来源 / Source**　*HIPPO: A Hierarchy-Preserving and Noise-Tolerant Pre-HLS Power Modeling Framework for FPGA*, ICCAD 2025, p. 5.

**原图图注 / Caption**　“Fig. 4: Hierarchy-Preserving Power Modeling.”

**复刻指标 / Fidelity**　1079 × 406 px · ink_iou **0.9587** · mae **3.97**（RGB，0–255）。复现命令为 `python3 draw.py`。

## 适用原文场景 / When to use

当段落既要解释“每个粒度用什么模型”，又要说明“低层预测值如何成为高层输入”时，可采用三栏并列结构。HIPPO 的横向粗箭头表示功耗特征跨层传递。每栏向下的灰箭头则指向负责该层预测的模型。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| 算术操作功耗与开关活动（SA）相关，存储器还需考虑容量 | 黄、绿、橙色节点对应乘法、加法和存储。存储箭头旁同时标注 Size 和 SA，三个箭头均指向标定框 | `operation()`、`NODE_STYLES` |
| 内循环中的操作具有数据依赖 | 蓝色虚线圈出循环体，下方有向图复用左栏节点的颜色，SA₁、SA₂ 标示局部活动量 | `loop_box()`、`inner()` |
| 低层预测功耗成为高层特征之一 | 栏间粗箭头标注 Pwr.，节点旁的特征向量将 Pwr. 与其他特征并列 | `power_transfer()`、`features()` |
| 满足功耗阈值条件的内循环可聚合为超节点，并继承依赖关系 | 蓝、红虚线区分两个循环体，灰色连线将循环体与对应节点配对，黑色有向边表示节点间依赖 | `nested()`、`node()`、`arrow()` |
| 预测方法随粒度变化 | 底部三框依次标注 Analytical、Inner GNN、Outer GNN Power Model | `build()` 中的 `outputs` |

## 可迁移改造点 / Adaptation guide

- **换层级或模型**　修改 `LAYOUT["panels"]` 的标题、边界和箭头中心，并同步更新 `build()` 的绘制函数序列与 `outputs`。为同时展示代码和聚合图的层级留出较宽的一栏。
- **换示例程序**　在 `code_line()` 和 `loop_box()` 中改循环文本，在 `inner()`、`nested()` 中改节点位置与有向边端点。节点颜色由 `PALETTE` 和 `NODE_STYLES` 统一管理。
- **换预测量**　同步修改 `power_transfer()` 的传递量名称和 `features()` 的向量首格。若需逐项展示延迟、总功耗和动态功耗，可展开三个单元格并调整宽度。

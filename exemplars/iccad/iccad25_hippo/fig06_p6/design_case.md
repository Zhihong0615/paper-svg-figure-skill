# 阈值驱动的层次图粗化 · Threshold-guided graph coarsening

**论文 / Source**　*HIPPO: A Hierarchy-Preserving and Noise-Tolerant Pre-HLS Power Modeling Framework for FPGA*，ICCAD 2025，p. 6。  
**图注 / Caption**　“Fig. 6: Adaptive dataflow coarsening strategy in HIPPO.”  
**复现 / Fidelity**　1075 × 479 px · ink IoU **0.9058** · MAE **3.69**（RGB，0–255）。

## 适用原文场景 / When to use

当方法段需要解释“同一外层循环中的两个内层循环，为何在最终数据流图里具有不同粒度”时，可用这一图式。并排追踪两个实例，从代码、子图和功耗估计一直追踪到外层图，让读者看到阈值决策如何改变图结构。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码与读法 | Python 入口 |
|---|---|---|
| 分解嵌套循环，为每个内层循环建立子图 | 代码中的蓝、红虚线框各对应一个同色实线椭圆。圆点代表运算，黑色有向边表示依赖。 | `loop_listing`、`subgraphs` |
| 预训练模型给出内层功耗估计 | 两条路径进入同一个绿色 GNN 模块，输出分别标为 Inner 1 Power 和 Inner 2 Power。 | `power_model` |
| 估计值高于噪声相关阈值时，粗化为超节点 | 橙色折角框标出阈值（论文采用 10 mW）。蓝色 Aggregate 箭头通向超节点，特征条中的 Pwr. 和省略号代表功耗及其他特征，如延迟、动态功耗。 | `power_model`、`nested_graph` |
| 低于阈值时保留内部依赖 | 黑叉截断红色粗化箭头。沿 Preserve 弧线可在外层图的红色虚线椭圆中找到原来的四节点子图。 | `LOWER_NODES`、`LOWER_EDGES`、`nested_graph` |
| 外层循环展开时，超节点随之复制并继承依赖 | 左侧 unroll factor=2 对应右侧两组带特征条的蓝色节点。黑色箭头交代它们与其余节点的连接。 | `loop_listing`、`LAYOUT["features"]`、`nested_graph` |

## 可迁移改造点 / Adaptation guide

- **替换实例**　修改 `loop_listing` 的代码和展开因子，再调整 `UPPER_NODES`、`UPPER_EDGES`、`LOWER_NODES` 和 `LOWER_EDGES` 的节点与边。保留分支在输出图中复用同一组拓扑数据。
- **替换判据**　在 `power_model` 中修改估计量、比较符和阈值标签，并在 `nested_graph` 中同步修改超节点特征。改变展开因子时，同时更新特征条、节点与依赖边的数量。
- **调整版式**　`LAYOUT` 控制画布、阶段括线、模型框、层次分界与输出图位置。`PALETTE` 控制跨阶段配色，`FONTS` 与 `FONT_FIT` 控制字体及其视觉尺寸。

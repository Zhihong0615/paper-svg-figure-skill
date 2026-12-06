# 双实现域的混合网络架构图 · Hybrid network architecture

**论文**　*HGQ-LUT: Fast LUT-Aware Training and Efficient Architectures for DNN Inference*，FCCM 2026，图 3，第 7 页。

**原图注**　“Figure 3. The hybrid architecture used for TGC Muon Tracking task with matmul-based dense layers (Plain HGQ) and LUT-Dense layers (HGQ-LUT).”

**复现指标**　1018 × 524 px，ink_iou = 0.8951，mae = 2.66。

## 适用原文场景 · When to Use

当段落需要解释同一条推理路径为何分段采用不同计算方式时，可用虚线标出实现切换的位置，并用箭头保留跨域的数据依赖。本文报告，全 LUT-Dense 方案在 TGC μ 子径迹追踪上出现精度下降，并推测这与高维输入中每个二值特征的信息量较低有关。读者可沿三路输入追踪特征如何汇合，再看低延迟 LUT 输出头从哪一层开始。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| 三路输入具有不同特征维度 | 入箭头下标注 (50, 3)、(50, 2)、(50, 2) | `inputs()`、`LAYOUT["input_shapes"]` |
| 常规网络提取特征 | 每路先经 Conv1D 与 Flatten，虚线左侧的 Dense 框标注输出宽度 50 | `inputs()`、`conventional()` |
| 多路特征逐级融合 | 箭头确定流向，圆圈加号表示相加，Hard Tanh 框标明激活位置 | `arrow()`、`summation()`、`activation()` |
| 特征提取与输出头采用两种实现 | 两侧标题标明实现方式，跨越竖向虚线的箭头进入第一个 LUT-Dense 框 | `implementation-regions` 组、`LAYOUT["divider_x"]` |
| 最终输出头使用 LUT-Dense | 三个宽度为 24 的 LUT-Dense 层自上而下串联，末端单独标注输出形状 (1,) | `output_head()` |

## 可迁移改造点 · Adaptation Guide

- **输入与拓扑**　修改 `input_y`、`input_shapes` 和 `dense_origins`，再按新模型的依赖关系调整 `conventional()` 中的箭头端点和求和节点。
- **实现边界与输出头**　按分工移动 `divider_x` 并修改域名。改变头部层数时，同步更新 `lut_y`、`output_head()` 中的箭头终点、层宽及最终输出形状。
- **样式与裁切**　用 `PALETTE`、`FONTS` 和 `TEXT_FIT` 调整用色及排字。`margin()` 还原了原始截图左缘的邻图残片。另绘独立架构图时可省略此调用。

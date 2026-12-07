# 双层算法流程图 · State sequence above an optimization workflow

**论文**　《Quality-Preserving Legalization for Analytical Floorplanning》，ICCAD 2026，Figure 2。

**图注**（按所提供的节选）　“Figure 2: End-to-end pipeline of our legalization framework, illustrated on bp_fe_top (nangate45). Preprocessing (done once) constructs the mosaic floorplan”

**复现指标**　2071 × 644 px，ink_iou = 0.9692，mae = 2.71。两端的单元分布、微小实例名及优化曲面采用示意性重建。

## 适用原文场景 · When to Use

当方法段落同时描述**表示如何改变**和**哪些操作需要重复**时，可用上排展示同一样例的中间状态，下排对齐产生这些状态的算子。本例在迭代之前固定拓扑，因此双树位于预处理末端，位置更新则进入单独的闭环。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| 从分析式布局得到合法布局，同时保持宏块位置与拓扑 | 首尾使用同一组彩色宏块；对应宏块保留颜色，坐标发生变化 | `placement()`、`MACROS` |
| 考虑最小间距的 padding，随后统一缩小 | Preparation 框中用两行副标题说明操作，上方显示缩小后的宏块 | `STAGES`、`macro_schematics()` |
| 以宏块和填充块构成 mosaic floorplan | 用共享边界拼合矩形，浅灰填充块补全空隙 | `mosaic-partition` 组 |
| MFTB 将镶嵌布局编码为双二叉树，固定拓扑 | 白色与绿色节点组成两棵树，分别标记 τ⁺ 和 τ⁻ | `twin_trees()` |
| 固定拓扑后，迭代最小化宏块的 ℓ² 位移 | 绿色区域内用顺时针箭头连接前向计算、损失、自动微分和更新；上方曲面箭头示意下降方向 | `workflow()`、`landscape()` |

## 可迁移改造点 · Adaptation Guide

- 更换算例时，按实例身份同步编辑两组 `MACROS` 坐标及 `MACRO_COLORS`，保持首尾可追踪。
- 更换算法时，用 `STAGES` 更新一次性步骤，在 `workflow()` 中调整分组范围、连接箭头和迭代环。双树由 `twin_trees()` 中的节点与边定义。
- 曲面与底部等高线共用 `elevation()`。修改 `LOBES` 可改变示意地形，有实际损失函数时可直接替换该函数。`LAYOUT` 控制投影尺度和网格密度，`PALETTE` 与 `FONTS` 控制流程图配色和字体。

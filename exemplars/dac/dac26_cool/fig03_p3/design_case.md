# 从封装点云到逐点温度场 · Point-cloud thermal prediction pipeline

**论文出处**　*COOL: A Cooling-Aware Point Transformer Framework for Thermal Prediction in Advanced 3D/3.5D IC Packaging*，DAC 2026，Figure 3。[论文上下文](paper_context.md)

**原图图注 / Caption**

> Figure 3: The framework of COOL. Point clouds representing heterogeneous 3D/3.5D IC assemblies are preprocessed with material and structural features and processed by a boundary-aware point transformer. A regression head predicts per-point steady-state temperatures, while the training loss enforces data fidelity, boundary conditions, and physics-inspired consistency.

**复现指标**　2035 × 642 px，ink IoU **0.9544**，RGB MAE **5.81**。逐像素最大通道误差 ≤ 15 的比例为 **89.82%**。点云和温度场由参数化示意重建。[渲染对比](compare.png) · [完整指标](metrics.json)

## 适用原文场景 / When to use

适合方法节首次介绍完整推理流程的段落，尤其是读者需要理解“一个物理采样点携带哪些信息，以及这些信息如何产生一个预测值”时。本例把封装拆为材料与结构两条支路，再用编号把支路连回单点特征向量。训练损失放在网络下方，让读者可以沿水平方向连续读完推理过程。

## 原文语义 → 视觉元素映射 / Text-to-visual mapping

| 论文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| 异质 3D/3.5D 封装的点云表示 | 实体封装与采样点阵上下对齐，保留相同的散热鳍片和层叠轮廓 | `package_input()` |
| 材料属性与结构身份 | 材料图标标注 Cu、Si 等类别，结构分解图按层标注 die、interposer、TIM 与凸点 | `materials()`、`geometry()` |
| 点坐标与物理特征 | 圈选三维点并连接特征向量，四个编号对应材料、几何 ID、三通道功率及边界条件 | `encoding()`、`FEATURES` |
| 边界感知 Point Transformer | 蓝色降采样层逐级缩短，粉色升采样层逐级增高，上方连线连接对应尺度 | `network()`、`STAGES` |
| 逐点稳态温度 | 多层感知机收束到单个输出节点，虚线放大框展示单个 chiplet 的预测温度分布 | `network()`、`prediction()` |
| 训练时的数据、边界与物理一致性约束 | 橙色虚线框内并列展示数据项、Robin 与 Neumann 边界项、物理项及各自权重 | `objective()` |

## 可迁移改造点 / Adaptation guide

- **换输入对象**时，在 `package_input()` 中同步修改实体几何与点阵投影，使两种表示保留可辨认的对应关系。
- **换特征**时，修改 `FEATURES` 和 `encoding()` 中的向量分段、编号、连线终点与文本宽度。材料或结构类别在各自绘图函数中调整。
- **换网络与任务**时，通过 `STAGES` 设置各层位置、高度和投影深度，再同步调整跨层连线、回归节点和 `prediction()` 中的输出场。训练公式在 `objective()` 中独立编辑。
- **换版式**时，先改 `LAYOUT` 的画布与面板边界，再移动对应语义组及跨组连线。主色与字体分别集中在 `PALETTE` 和 `FONTS`。

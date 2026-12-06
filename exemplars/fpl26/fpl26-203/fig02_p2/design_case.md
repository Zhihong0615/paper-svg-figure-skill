# 渐进剪枝与一步剪枝的同预算比较 / Pruning trajectories at a shared budget

**论文来源**　*RQP: Resource-Oriented Quantiser Pruning for Neural Networks on FPGAs*, FPL 2026, Fig. 2.

**原图注 / Caption**

> Fig. 2. RQP overview: The blue and green trajectories illustrate the progressive reduction of weight bit width, activation bit width, and the corresponding EBOPs during HGQ training, together with the associated pruning process. In contrast, the red trajectory denotes RQP, which starts from a high bit-width network, applies one-shot continuous quantiser bit-width pruning to reach the vicinity of the target budget directly, and then performs bidirectional resource adjustment to search for the optimal subnetwork near the target resource budget.

**复现指标**　2015 × 303 px，ink_iou = 0.9547，mae = 2.55。

## 适用原文场景 / When to Use

当论文需要说明两种训练策略如何从高预算模型抵达相同的资源预算，并比较该预算下的准确率时，可采用此构图。连续的网络快照交代结构变化，跨阶段长箭头交代一步法跳过的训练过程。右侧小图把“如何得到子网络”与“该子网络在预算处表现如何”联系起来。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| 高比特宽度起点 | 左端全连接网络用等粗黑线绘制，下方标出 100,000 EBOPs | `STAGES` 的 dense 条目、`BUDGETS` |
| HGQ 逐步降低权重和激活位宽 | 蓝绿成对箭头串起中间状态；节点轮廓变细，部分连接变为虚线或消失；预算依次降至 80,000、1,000 和 400 | `training_arrows()`、`network()` |
| RQP 对连续量化器位宽执行一次剪枝 | 顶部浅红长箭头跨过中间状态，落在红色强调的 RQP 子网络上方 | `one-shot-pruning` 组、`STAGES` 的 rqp-400 条目 |
| 双向 β 调度在目标预算附近搜索 | 红色上下双箭头配合正负号与竖排微调标签，表达资源可以增减 | `adjustment()` |
| 在同一资源约束下比较准确率 | 两个 400 EBOPs 标签分别用虚线引到曲线标记；斜箭头标出目标预算处的最优准确率 | `budget_guides()`、`accuracy_plot()`、`CURVES` |

## 可迁移改造点 / Adaptation Guide

- **换网络结构**　编辑 `STAGES` 中每层的节点串和相邻层连接矩阵。矩阵每一行对应源节点，每一列对应目标节点；点号表示缺边。以 `LAYOUT` 调整节点半径、层间距和行距。
- **换资源代理或预算**　同步更新 `BUDGETS`、`budget_labels()` 的单位以及 `budget_guides()` 的端点，让标签仍能对应正确的曲线标记。
- **换比较结论**　修改 `CURVES` 的贝塞尔控制点、`accuracy_plot()` 的标记与注释。原图曲线用于示意预算与准确率的关系；绘制实测结果时应按新论文的数据定位。
- **换版式**　通过 `PALETTE`、`FONTS` 和 `LAYOUT` 统一颜色、字体与画布尺寸。`clip_top` 控制原图上边缘可见的浅红箭弧。

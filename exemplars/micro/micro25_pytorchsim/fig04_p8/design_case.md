# 编译工作流与操作图展开 · Compilation workflow with TOG detail

**论文来源**　*PyTorchSim: A Comprehensive, Fast, and Accurate NPU Simulation Framework*，MICRO 2025，图 4。

**原图注**　“Figure 4: (a) Compilation workflow with simplified example IR pseudo-codes. (b) Example TOG.”

**复现指标**　2117 × 585 px，ink IoU **0.9519**，MAE **3.67**。比较图中的残差主要集中在替代字体的字形与抗锯齿边缘。

## 适用原文场景 · When to use

当论文同时解释“模型经过哪些中间表示”和“最终产物包含哪些操作”时，可将工作流与一个具体输出并列。本文第 7 页讨论与 MLIR 基础设施衔接困难的框架。读者可从 Aten IR 向下沿 External Ops. 支路直达 TOG，再向右查看 TOG 如何表达数据搬运、循环与计算依赖。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文概念 | 图中的视觉编码 | 源码位置 |
|---|---|---|
| Aten IR 可通过外部 pass 降低 | 从 FX Graph (Aten IR) 向下分叉。外部路径穿过 External Ops.，沿底部进入 TOG | `workflow()`，`BOXES` |
| 常规路径经过代码生成与降低 | 两个虚线框划分 MLIR 阶段。蓝色圆角框标识处理步骤，直角框标识 IR 或输出 | `BOXES`，`box()` |
| 同一段运算在不同阶段的表示 | 两块伪代码以点线连到相应 IR。绿色注释标出矩阵乘、融合 ReLU、数据搬运和栈操作 | `LABELS`，`example-leaders` 组 |
| 同一 NPU MLIR 支持两种输出 | LLVM/Clang 通向 Machine code，Loop analysis 通向 TOG。点线将 TOG 连到右侧示例 | `workflow()`，`BOXES` |
| TOG 中的数据依赖与运算时长 | 灰色循环节点控制范围，两列青色 DMA 节点表示两路输入，绿色计算节点标注周期。右侧大括号按活动分组 | `tog_detail()`，`brace()`，`LABELS` |

## 可迁移改造点 · Adaptation guide

- **替换中间表示**　在 `BOXES` 调整节点边界、圆角和填色角色，在 `LABELS` 修改对应文字和基线。阶段名称、代码片段、下标与注释均为可编辑文本。
- **重排编译路径**　在 `workflow()` 修改箭头端点与折点。若外部 pass 输出另一种表示，将底部长箭头接到该输出，并同步调整示例引线。
- **更换执行示例**　用实际依赖关系调整 `tog_detail()` 的并行列和汇合点，同步修改循环层级、周期变量及大括号覆盖的行。
- **调整版式**　`LAYOUT` 控制画布、线宽与虚线节距，`PALETTE` 和 `FONTS` 控制颜色及字族。

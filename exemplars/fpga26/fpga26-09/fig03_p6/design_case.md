# 弹性电路改写图谱 / Elastic circuit rewrite atlas

**来源**　FPGA 2026，*EagerlyElastic: Correct-by-Construction Eager Execution in Dynamically-Scheduled HLS*，图 3。

**原图图注 / Caption**

> Figure 3: A selection of key elastic circuit rewrites patterns, formally verified to preserve correctness, which enable eager execution. Rewrite A enables eager execution on straight data paths, while Rewrite B, C and D enables eager execution to continue when control flow converges.

**复现精度**　2112 × 1027 px，ink_iou = 0.9786，mae = 0.84（0–255 色阶）。

## 适用原文场景 / When to Use

当论文提出一组局部电路改写规则，且每条规则的正确性依赖特定输入条件时，可用一列呈现一条规则。读者从上往下跟踪同一组端口，辨认哪些算子移动、哪些控制连接增加，再从列底读出该改写允许的执行行为。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 生成器结构 |
|---|---|---|
| 在给定上下文中保持正确性的改写 | 上下两个电路框以粗箭头连接，列底列出 token 计数约束 | 每个 `rewrite_*` 函数含 before、transition、after、notes 四组 |
| A 将抑制器下移，允许无副作用的 Unit X 提前计算 | 紫色 Supp. 从黄色 Unit X 上方移至下方；读者可沿 D、E 两条路径逐一比较 | `rewrite_a` 中的 `operator`、`wire` 和端口标签 |
| B 允许两条数据路径越过 mux 提前执行，C 只允许其中一条 | 对照两列下图的控制支路；绿、粉色块将相关算子归组，T/F 标明选择关系 | `rewrite_b`、`rewrite_c` 中的分叉、选择及初始化算子 |
| D 在启动时及 C 为 False 的循环出口允许一个 A token 提前通过 | 沿下图的回路线追踪 Fork、Init. F 和 Mux，再看控制信号如何抵达 Supp. | `rewrite_d` 中的折线、箭头和抑制器侧面的小圆端口 |

## 可迁移改造点 / Adaptation Guide

- 复制拓扑最接近的 `rewrite_*` 函数，调整上下两图的 `operator` 位置、`wire` 路径和端口。坐标以像素表示；弧形跨线用于区分相交的独立线路。
- 更新 notes 组中的前提与执行效果。迁移 A 时应保留或重新论证无副作用与每端口一进一出的 token 约束。
- 用 `PALETTE` 调整算子类别配色，用 `FONTS` 调整三种文字层级。用 `LAYOUT` 控制画布、描边、箭头和端口尺寸；增减列时同步移动 `main` 中的分隔线。

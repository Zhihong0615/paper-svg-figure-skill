# 共现图遍历与张量行复用 / Graph traversal and tensor-row reuse

**出处 / Source**　*TensorPrism: Rethinking Sparse High-Order Tensor Acceleration via Co-Occurrence Graph*, ISCA 2026, Fig. 7.

**原图图注 / Caption**　“Fig. 7. Proposed co-occurrence graph-based dataflow for multidimensional tensor reuse.”

**复现指标 / Fidelity**　1004 × 1090 px，ink IoU **0.9467**，MAE **3.04**（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当论文用图遍历来定义稀疏计算的执行顺序，并需要解释哪些数据在连续运算间被复用时，可采用这种布局。上半部先给出缩并式与非零元分布，下半部每行只解释一个阶段。读者可以从图上的一次推送或拉取，横向追踪到具体的输入元素、复用的操作数行和输出行。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中如何读出 | 绘制入口 |
|---|---|---|
| 沿 K 维缩并，保留 I、J、L | 顶部公式与三个带维度标记的操作数对齐。A 下方将三个 J 切片展开，有色格标出非零元 | `overview()`、`cube()`、`SLICES` |
| 依据共现图选择 push 或 pull | 左侧阶段图保留相同的节点索引，当前参与的节点着色，其余淡化。源点、箭头和虚线圈出的目标对一起指明一次遍历 | `STAGES`、`graph()`、`BANDS` |
| K₀ 向 (I₂, J₀) 和 (I₀, J₀) 推送，复用 B[K₀, :] | 第一行在 A 的 K₀ 列框出两个非零元，在 B 中只框一行。并排阅读两块矩阵即可看出同一行 B 服务于两个乘积 | `stage()` 中的 `selections` 与 `bands` |
| 部分积存入缓冲区 | 等号右侧的 C 用复合索引 (I, J) 标行。第一阶段的两个虚线框标出接收部分积的行 | `matrix()`、`output-1` SVG 组 |
| 从模内复用切换到模间复用 | 左侧括号将前三阶段与第四阶段分开。末行固定 I₁、改变 J，矩阵行色呼应不同 J 切片 | `INTER_NODES`、`INTER_EDGES`、`INTER_SLICE` |

## 可迁移改造点 / Adaptation Guide

- **换稀疏样例**　先改 `SLICES` 和 `INTER_SLICE` 的格子编码，再同步更新 `overview()` 中的立方体外表面，以及 `stage()` 中圈选的输入、操作数和输出行。
- **换遍历顺序**　用 `NODES`、`EDGES` 和 `STAGES` 描述节点、邻接关系和各阶段的源点与目标。调整 `PORTS` 可改变连线在圆周上的连接位置，调整 `BANDS` 可重定位目标对的虚线轮廓。
- **换版面**　从 `LAYOUT` 的画布、列坐标、各阶段矩阵顶边和格宽开始调整。阶段标题、运算符和高亮框的位置在 `stage()` 中。颜色与字族集中在 `PALETTE` 和 `FONTS`。

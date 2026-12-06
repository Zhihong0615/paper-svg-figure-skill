# 双图输入、同构标注输出 / Two input graphs and an annotated output

**来源 / Source**　*HACE: HLS-Tool-Agnostic CDFG Extraction from RTL Designs*, FPGA 2026, Figure 4, p. 6.

**原图图注 / Caption**　“Figure 4: Associating operations with BBs: Example of AG and CFG used as inputs of the algorithm of Step 4 in Section 3.3, and the annotated AG output.”

**复现指标 / Fidelity**　441 × 370 px · ink_iou = 0.9332 · mae = 1.59（RGB 色阶 0–255）。

## 适用原文场景 / When to Use

当论文用一张图表达操作依赖，用另一张图提供控制流约束，并据此推断每个操作的基本块归属时，可采用这一构图。左右两幅 AG 中每个节点的相对位置相同，读者可以逐个对照已知归属与推断结果。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文中的信息 | 图中如何读出 | 对应代码 |
|---|---|---|
| 初始已知绿色条件赋值属于 B2 | 输入 AG 的绿色等号旁已有红色 B2，红色虚线箭头指向该节点 | `OPERATIONS`、`assignment_graph()` |
| CFG 包含直接到 B3 和经 B2 到 B3 的路径 | 三个蓝圈用 B1、B2、B3 命名，箭头表示控制流方向 | `BLOCKS`、`CFG_EDGES` |
| 粉色无条件赋值没有前驱，先标为 B1 | 左支粉圈没有入边，输出 AG 在它上方添加红色 B1 | `AG_EDGES`、`ANNOTATIONS` |
| 橙色赋值的唯一前驱在 B2 | 加法节点的箭头向下进入橙圈，输出中两者均标 B2 | `AG_EDGES`、`ANNOTATIONS` |
| B1 与 B2 的共同后支配块为 B3 | CFG 两条路径在 B3 汇合。输出 AG 将乘法节点及下游蓝色赋值标为 B3 | `CFG_EDGES`、`OPERATIONS`、`ANNOTATIONS` |

## 可迁移改造点 / Adaptation Guide

- 换算例时，在 `OPERATIONS` 中定义运算符、圆心、轮廓色与文字基线，在 `AG_EDGES` 中指定连线折点。两个面板共享这套几何。
- 将新控制流写入 `BLOCKS` 和 `CFG_EDGES`，再分别更新 `assignment_graph()` 的初始标签和 `ANNOTATIONS` 的完整输出标签。
- 通过 `LAYOUT` 调整画布、左右 AG 间距、分隔线和圆半径。通过 `PALETTE` 和 `FONTS` 统一调色与字号；图名和面板标题的位置在 `assignment_graph()` 与 `build()` 中设置。

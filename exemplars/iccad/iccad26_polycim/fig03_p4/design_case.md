# 用迭代空间变换展示数据复用 · Iteration-space transformation for data reuse

**来源 / Source**　*PolyCIM: Improving Data Reuse in Digital CIM Accelerators with Polyhedral-Based Compilation*, ICCAD 2026，图 3，第 4 页。

**原图注 / Caption**　“Figure 3: Example of data reuse exposure with a Conv1D operator. Same-colored iteration points access the same input data.”

**复现指标 / Fidelity**　2134 × 406 px，ink_iou = 0.9695，mae = 2.40（RGB 通道以 0–255 计）。

## 适用原文场景 · When to use

当论文需要解释“哪些迭代访问同一输入，以及调度如何让它们按轴对齐”时，可使用此三联图。Conv1D 的输入下标为 `j+k`，因此沿对角线移动也能保持输入地址不变。依次画出原空间、分块结果和仿射变换结果，读者便能跟踪同一组点如何排列成行。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | 对应实现 |
|---|---|---|
| 两个输出通道、八个输出位置、宽度为三的卷积核 | (a) 伪代码给出循环界限。前后两层表示通道，每层有 8 列、3 行 | `code_inset()`、`space()`、`LAYOUT["layers"]` |
| 输入访问关系为 I[j+k] | 每个实心圆代表一次迭代，访问同一地址的圆在三个面板中保持同色 | `draw_nodes()` 的 `address`、`PALETTE["input"]` |
| 预分块控制后续空间扩张 | (b) 以四个位置为一块，将 j 拆成块号与块内位置，两块并列绘制 | `LAYOUT["tile"]`、`tile-zero` 和 `tile-one` 组 |
| 仿射调度使复用方向与阵列轴对齐 | (c) 以 p = jᵢ + k 为纵轴。每块内，相同 p 的有效点横向同色。点状边框的空心圆标出没有原迭代映入的位置 | `draw_nodes()` 的 `affine` 与 `valid`、`schedules()` |

## 可迁移改造点 · Adaptation guide

1. **换算子**时，先修改 `code_inset()` 的循环与访存表达式，再将新输入下标写入 `draw_nodes()` 的 `address`。为每个不同地址在 `PALETTE["input"]` 中分配一种颜色。
2. **换分块或调度**时，联动修改 `LAYOUT` 的 `positions`、`tile`、`kernel` 以及 `draw_nodes()` 的行数与有效域判定。在 `main()` 中配置对应数量的块，并在 `schedules()` 中同步更新公式。
3. **换版式**时，用 `LAYOUT["layers"]` 调整点阵原点与平面边框，用 `LAYOUT["axes"]` 移动轴尖和标签。`COL_X`、`COL_Y`、`TOP_Y` 保存原图列间距和对齐微差。改变点数后应同步调整框宽、框高、公式位置及画布大小。

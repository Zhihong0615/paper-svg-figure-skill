# 等价状态转移的双图对照 / Paired equivalent assignment graphs

**论文来源 / Source**　*HACE: HLS-Tool-Agnostic CDFG Extraction from RTL Designs*，FPGA 2026，Figure 3，p. 5。

**原图图注 / Caption**

> Figure 3: Portion of the AG from Figure 2b representing the conditional assignment of the current-state node to 𝑆1. The left graph explicitly uses the state constant 𝑆1 in the condition, whereas the right one does not, so HACE needs to identify it.

**复现指标 / Fidelity**　641 × 373 px，ink_iou = 0.9359，mae = 1.80。

## 适用原文场景 / When to Use

当论文指出两段 RTL 实现相同的状态转移，但从条件节点回溯时，状态依赖在一种实现中可直接读出，在另一种实现中需要推断，可采用这种并排图。把赋值目标和条件分支放在对应位置，读者就能沿同一条路径比较操作数。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| 两种 AG 表示相同的状态转移 | 两图顶部均由 S1 六边形指向蓝边赋值节点；竖点线划分面板 | `PANELS`、`constant()`、`assign` |
| 条件中显式可见的状态常量 | 左图的 S0、S4 直接输入两枚相等比较节点，便于从比较运算回溯到具名状态 | `original` 面板的 `upper-eq`、`lower-eq` |
| 需要恢复的状态依赖 | 右图展开 `[]` 取位操作；0、4 接入取位节点，1 接入相等比较节点 | `equivalent` 面板的 `upper-index`、`lower-index` 和操作数列表 |
| 赋值的触发条件 | 红色虚线标出比较结果和 !Cdata₁ 参与的布尔路径；两图保留对应的与、或节点 | `arrow()` 的 `condition` 颜色、`and` 和 `or` |

## 可迁移改造点 / Adaptation Guide

- 在 `PANELS` 中移动或增减节点，在 `SYMBOLS` 中配置运算符。若新案例改变了依赖关系，同步修改 `panel()` 里的箭头端点和操作数列表。
- 保持两图共同的输出和逻辑分支对齐，把新增运算放在相应比较节点的输入侧。用 `constant()` 替换状态名、位号和比较值。
- 用 `LAYOUT` 调整画布、节点半径、线宽和分隔线位置，用 `PALETTE`、`FONTS` 调整颜色和字体。运行 `python3 draw.py` 生成 SVG。

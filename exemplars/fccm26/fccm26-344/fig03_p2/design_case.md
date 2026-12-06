# 带行号的 fork–join 递归伪代码 / Numbered fork–join listing

**论文来源**　*NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*，FCCM 2026，图 3，第 2 页。

**原图注**　“Fig. 3: Fibonacci in task-level parallelism with typical fork-join approach. This style is challenging for hardware implementation as it requires support for context switching.”

**复现指标**　644 × 345 px，ink_iou = 0.9635，mae = 0.37。

## 适用原文场景 / When to use

当论证取决于几条指令的先后关系时，可用短代码清单让读者逐行核对。本例中，第 5、6 行派生两个递归任务，第 7 行同步，第 8 行才使用两个结果。正文据此讨论硬件实现中保存与恢复执行上下文的代价。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 图中证据 | draw.py 中的编码 |
|---|---|---|
| 递归终止条件 | 第 2、3 行用缩进把直接返回与条件关联 | `LISTING` 的缩进层级，`KEYWORDS` 中的 `if` 和 `return` |
| 创建两个子任务 | 第 5、6 行的 `spawn` 同列，结果变量与递归实参不同 | 两条同级语句共用 `LAYOUT["advance"]` 的等宽网格 |
| 同步后使用结果 | 独占一行的 `join()` 位于两次派生和 `x + y` 之间 | `LISTING` 的行序与 `draw_row` 的公共行距 |
| 正文引用具体步骤 | 灰色小字号行号与代码基线对齐 | `FONTS["number"]` 与 `PALETTE["number"]` |

## 可迁移改造点 / Adaptation guide

- 替换 `LISTING` 中的“缩进层级、语句”对，保留能支撑正文论点的最短执行片段。同步位置决定数据何时可用，应与新算法一致。
- 修改 `KEYWORDS` 与 `PALETTE` 可更换语法高亮规则。原图的品红色标出类型和控制关键字，两次黑色的 `spawn` 调用依靠重复和对齐表达并行结构。
- 根据最长语句和总行数调整 `LAYOUT` 中的画布尺寸、列宽和行距。`python3 draw.py` 使用原论文字体的矢量轮廓；`python3 draw.py --live-text` 生成使用 `FONTS` 中 Linux 字体的可编辑文本版本。

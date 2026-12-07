# 双栏指令序列对照 · Paired instruction listings

**论文**　*DECA: A Near-Core LLM Decompression Accelerator Grounded on a 3D Roofline Model*，MICRO 2025，第 7 页。

**图注**　“Figure 8: CPU core pseudocode DECA invocation.”（已合并断行。）裁片左侧是图 8，右侧是相邻的图 9，底部保留了图 9 图注的可见片段。

**复现指标**　899 × 489 px，ink IoU **0.8920**，MAE **2.20**。

## 适用原文场景 · When to use

当论文需要解释一条新指令如何改变循环中的操作顺序时，可并排给出相同工作负载的两段伪代码。本文让读者沿同一下标追踪左栏第 2 行的元数据写入和第 8 行的 tile 装载，再对照右栏第 4 行如何用一次 TEPL 完成这两项工作。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文语义 | 画面编码 | Python 实现 |
|---|---|---|
| CPU 向交替使用的 Loader 写入元数据，触发后续取数 | 左栏第 2、6 行用红色 ST 标出写入，用 ldr1、ldr2 下标标出目标 | `store1`、`store2` 与 `PALETTE["store"]` |
| 写入控制寄存器与后续装载之间需要保持顺序 | 红色 Fence 独占一行，每轮重复出现 | `LISTINGS["memory-mapped"]` 中的 `fence` |
| CPU 装载上一块 tile 并执行 GeMM | TLoad、TComp 的操作数复用寄存器名，赋值箭头指出写入目标 | `register()`、`indexed()`、`arrow()` |
| ISA 扩展将元数据写入和装载合为 TEPL | 右栏蓝色 TEPL 与黑色 TComp 交替，沿用左栏的寄存器命名 | `LISTINGS["isa-extension"]` 与 `PALETTE["tepl"]` |
| 展示的是循环片段 | 两栏首尾的点列表示省略代码；独立行号支持正文引用 | `dots` 与 `listing()` |

## 可迁移改造点 · Adaptation guide

1. 在 `LISTINGS` 中安排两种方案的行序。新增操作时，在 `instruction()` 中定义操作码、目标寄存器与源操作数。
2. 用 `indexed()` 统一修改迭代下标，用 `PALETTE` 指定需要对照的指令颜色。两栏共享的计算操作沿用同一颜色。
3. 在 `LAYOUT` 调整列起点、首行基线、行距、字符间距和横线位置。换用完整图幅时，在 `main()` 中替换裁片图注。字形与字号由 `FONTS`、`GLYPHS` 和 `DEFAULT_GLYPHS` 控制。

# 显式续延的双任务代码清单 / Two-task continuation listing

**出处 / Source**　*NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*, FCCM 2026, Fig. 4.

**原图注 / Caption**　“Fibonacci in task-level parallelism with explicit continuations. This is more suited for hardware as each function executes till termination and no context switching is needed.”

**复刻指标 / Final render**　745 × 421 px · ink_iou **0.9532** · mae **0.63** (0–255).

## 适用原文场景 / When to Use

当论文主张“任务可以执行到结束，无需挂起并保存上下文”时，读者需要看清子任务把值送到哪里，以及由谁执行后续运算。本例用 11 行代码将两条返回路径并置。基本情形直接把结果发给续延，递归情形先指定接收结果的求和任务。这也解释了下一幅硬件图中为何有两种任务类型。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 读者在图中看到的证据 | draw.py 中的编码 |
|---|---|---|
| 基本情形直接完成 | 第 2–3 行将条件与缩进的 `send_argument (k, n)` 配对 | `LINES` 保留缩进，`KEYWORDS` 将 `if` 标为洋红 |
| 依赖通过续延显式表达 | 第 6 行先出现 `spawn_next sum (k, ?x, ?y)`，两个待填参数可逐一辨认 | `draw_line` 将字符放在固定列上，保留两个问号 |
| 两个递归任务独立产生输入 | 第 7–8 行的 `spawn fib` 对齐，参数分别为 `(x, n-1)` 和 `(y, n-2)` | 两行使用相同缩进和 `LAYOUT["pitch"]` |
| 求和由单独的任务完成 | 空白的第 9 行隔开两个任务，第 11 行把 `x+y` 发给 `k` | `LINES` 中的空字符串保留行号，第二个声明回到首列 |

## 可迁移改造点 / Adaptation Guide

- 修改 `LINES` 中的任务、参数和返回值，用空格定义嵌套层级，用空行隔开独立任务。
- 在 `KEYWORDS` 中选择需要强调的词，在 `PALETTE` 中设置代码、关键字和行号颜色。原图突出 `if`、`else` 和 `int`。
- 用 `LAYOUT` 调整画布、首列位置、行距和字宽。等比缩放代码时同步修改 `outline_scale` 和 `pitch`。`FONTS` 设置行号和新增字符的字体。
- 运行 `python3 draw.py` 重新排版。`GLYPHS` 复用论文矢量字形，SVG 按行和词分组。

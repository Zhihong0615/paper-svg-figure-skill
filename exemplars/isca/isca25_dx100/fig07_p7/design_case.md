# 编译器逐步降级图 / Compiler lowering by example

**论文来源 / Source**　《DX100: A Programmable Data Access Accelerator for Indirection》，ISCA 2025，§4.2，图 7。

**原图图注 / Caption**　“Figure 7: Compiler infrastructure: (a) Legacy gather code, (b) Performing tiling on the single loop, (c) Identifying and hoisting the indirect loads, and (d) Inserting DX100 API calls.”

**复现指标 / Fidelity**　872 × 1223 px，ink_iou = 0.9584，mae = 3.92（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当论文要解释编译器如何把一次间接访问变成可卸载的批量操作时，可让读者沿同一个表达式逐步阅读代码。这里用四个快照跟踪 `A[B[i]]` 的索引、载入值与消费者，面板之间的三行说明分别指出哪次变换产生了下一段代码。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念 | 读者在图中看到什么 | draw.py 中的编码 |
| --- | --- | --- |
| C/C++ 中的间接读取 | (a) 的三行代码给出原始循环、取值与计算，供后续对照 | `legacy-gather` 面板，白底黑框 |
| 降至 MLIR，并通过分块暴露批量访问机会 | (b) 的浅绿带标出外层块循环与内层逐元素循环；下方两条 load 展开索引依赖 | `tiled-loop` 的 `lines` 与 `highlight` |
| 提升间接载入，分离生产者与消费者 | (c) 将分配队列、批量读取及入队放在绿带内；下方循环用 dequeue 取得计算所需的值 | `packed-load` 面板，操作名加粗，缩进表示作用域 |
| 按依赖生成异步 DX100 指令，并在读取前同步 | (d) 的 SLD 生成索引块 %T0，ILD 使用它取得 %T1；Wait 位于核心读取 %T1 之前 | `dx100-api` 面板，三个 API 共享绿带，绿色注释解释 tile ID |

## 可迁移改造点 / Adaptation Guide

- 在 `PANELS` 中替换各阶段示例。每条 `lines` 记录指定缩进级别与源码，用一对星号标识需要加粗的操作名。
- 在 `PASSES` 中修改面板间的说明，使动词对应下一面板中可见的变化。改动代码行数时，一并调整面板的 `box`、首行 `baseline`、高亮区间 `highlight` 和说明文字坐标。
- 用 `LAYOUT` 统一画幅、列距和行距，用 `PALETTE`、`FONTS` 管理颜色和字族。`TYPE_STYLES` 与 `BOLD_STYLES` 控制等宽网格内的字形微调。

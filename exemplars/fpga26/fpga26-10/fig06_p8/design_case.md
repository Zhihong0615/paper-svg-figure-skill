# 实验流程与双图对照 · Experimental flows and paired CDFGs

**来源 / Source** — *HACE: HLS-Tool-Agnostic CDFG Extraction from RTL Designs*, FPGA ’26, Figure 6.

**原图注 / Caption** — “Figure 6: (a) Experimental flows: providing CDFGs produced by HACE from LegUp and Vivado circuits to Bambu’s and Dynamatic’s backend (i.e., scheduler), (b) LegUp-generated CDFG and (c) HACE-generated CDFG from the corresponding RTL for the benchmark gsum.”

**复现指标 / Fidelity** — 1963 × 844 px · ink_iou **0.9398** · mae **1.18**.

## 适用原文场景 / When to use

当实验段落同时讨论工具组合和中间表示时，左侧流程图交代各组电路的来源，右侧用同一个基准程序对照原生图与从 RTL 提取的控制与数据流图（CDFG）。读者可以用流程编号定位面积和性能表中的比较组，再依据基本块、指令和回边检查两种表示的结构。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| LegUp 与 Vivado HLS 分别产生 RTL | 上下两行均以 C/C++ 为起点，橄榄色前端框经标为 .v 的箭头连接黑框 HACE | workflow、PALETTE |
| HACE 提取的 CDFG 供两种调度器使用 | 每行在 HACE 后分叉，.mlir 标注对应中间表示，蓝框区分 Bambu 和 Dyn. | workflow |
| 表 2 和表 3 的电路来源 | 第一行两路输出标 ①②，对应表 2。第二行标 ③④，对应表 3 | workflow 的 first_step |
| gsum 的 LegUp 原生图与对应 RTL 的 HACE 提取图 | (b)、(c) 并排保留各自的基本块和指令。操作数呈现数据依赖，T/F 出口与有向回边呈现控制流 | LEGUP_BLOCKS、HACE_BLOCKS、graph |

## 可迁移改造点 / Adaptation guide

- **替换实验组合** — 在 workflow 中更新前端、后端和文件格式标签，用 first_step 将输出编号对齐新论文的表格。
- **替换程序实例** — 在两组 BLOCKS 中编辑块号、矩形边界和指令文本。为条件跳转启用 T/F 底栏，然后在对应的 ROUTES 中指定连线折点和终点。
- **重排版面** — 按最长指令和行数调整块宽、块高，再用 LAYOUT 调整画布、两行流程的间距和文字缩进。PALETTE 与 FONTS 控制配色和字体。

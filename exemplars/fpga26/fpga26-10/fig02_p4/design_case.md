# 从 RTL 到 CDFG · Graph reconstruction sequence

**Archetype**　用同一段程序的六种图表示，展示控制流与数据依赖的逐步恢复。  
**Paper**　*HACE: HLS-Tool-Agnostic CDFG Extraction from RTL Designs*，FPGA ’26，Figure 2。  
**Final metrics**　2043 × 866 px，ink_iou = 0.9577，mae = 1.13。

## 原图图注 · Caption

> Figure 2: HACE’s steps from HLS-produced RTL netlist to the CDFG of the originating code for the example C code from Section 3. HACE starts from an AST (a) and transforms it into an Assignment Graph (AG) (b) using an external parser. HACE elaborates the AG to separate the data and control subgraph; dotted red arrows represent the control interaction (i.e., conditions) between the two subgraphs. Then, HACE reconstructs the FSM-Datapath Graph in (c), and associates each node with the corresponding state. In (d), HACE merges the memory nodes and, in (e), it extracts the CFG. In (f), it instantiates phi nodes and separates all the datapath nodes into BBs. The final step generates branches for each BB and connects them with the corresponding condition, resulting in a complete CDFG corresponding to that of the original C code.

## 适用原文场景 · When to Use

当论文声称能从低层实现恢复源程序结构时，读者需要看到每一步如何改变节点与边的含义。本文以访问数组 A 的同一段 C 代码贯穿全图。读者可从中间图的读写端口跟到合并后的存取操作，再到最终基本块中的指令。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码与阅读线索 | 绘图函数 |
|---|---|---|
| RTL 语法树 | T1–T3 分行排列，圆角框中的语句与运算符按父子关系相连。 | `ast` |
| 赋值图中的控制交互 | 黑色实线串接赋值与计算，红色虚线 `Cfsm`、`Cdata` 标明跨子图传递的条件。 | `assignment_graph` |
| 恢复状态机并关联操作 | 蓝色 S0–S5 描述状态转移，绿色描边标出数据通路。运算旁的红色状态编号说明该运算在哪些状态执行。 | `fsm_datapath` |
| 合并内存节点 | 前一栏分散的地址、数据与使能端口收拢为 `st` 和 `ld` 节点，同时保留状态编号。 | `memory_merge` |
| 提取控制流 | 右上角蓝色 B0–B4 取代状态编号，带条件的边连接基本块。 | `cfg` |
| 实例化 φ 并生成分支 | 右下角虚线框圈出各基本块。沿运算依赖可追踪 φ 的输入，沿条件边可追踪到 `br`。 | `cdfg` |

## 可迁移改造点 · Adaptation Guide

- **替换示例程序**　在各面板函数中改写 `label` 的操作名、状态和块编号。增减节点时，同步修改 `route` 的折点与 `arrow_tip` 的端点。
- **替换图形语法**　在 `Panel` 中统一调整椭圆、端口框和常量多边形。用 `PALETTE` 区分控制、数据与谓词，用 `DASHES` 区分条件线与面板分隔线。
- **调整版式**　用 `LAYOUT` 设定画布和默认字号，用 `FONTS` 选字体。面板坐标以像素为单位。改变阶段数时，同时调整 `render` 的面板列表、`dividers` 的位置及面板标题。

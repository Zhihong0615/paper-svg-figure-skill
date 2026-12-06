# 带反馈累加的流式数据通路 / Streaming accumulator with loopback

**论文出处**　*SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry*，FPGA ’26，第 7 页。

**原图图注**　“Figure 7: Contraction unit architecture diagram.”

**复刻验证**　996 × 325 px，ink_iou = 0.9643，mae = 1.97（0–255 灰阶单位，按 RGB 通道平均）。

## 适用原文场景 / When to Use

当段落解释“如何在连续输入的同时，让部分结果按需再计算”时，可用此图追踪单个数据包。本文要求相邻 quartet 之间的累加不中断。路由器依据运行时提供的累加项数与间距，选择待相加的数据包，并在结果返回后决定继续累加或送往末级。水平主线与下方回路让读者能从同一路由节点追踪两种去向。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | draw.py 对应结构 |
|---|---|---|
| 并行输入先做归约 | 左侧括号界定输入集合，三支箭头与省略号表达可变并行度，一支箭头送出归约结果 | `input_lanes`、`parallel-inputs`、`reduction-output` |
| 路由器按运行时信息分派数据包 | 绿色 Packet Router 框中的灰色选择器与分支表示路由选择；项数和间距由正文说明 | `router` 组内的路径与多边形 |
| 每次选取一对包求和 | 两支向下箭头分别标记 a、b，共同进入 Loopback Sum | `operand-a`、`operand-b`、`loopback` |
| 结果经历回路延迟，再次参与选择 | 从 a+b 沿底部折线向左读，经过粉色 Line Buf，最后由箭头重新进入路由器 | `buffer`、`buffer-return` |
| 满足输出条件的数据包前送 | 顶部直行箭头标注 “completed or partial sums”，通向虚线 Final Sum 框 | `completed-output`、`final` |
| 图中三个流水模块的启动间隔均为一个周期 | 各模块名称下方重复标记 (II=1)，与反馈延迟分开表达 | `headings` 中的第二行或第三行 |

## 可迁移改造点 / Adaptation Guide

- **改变并行度**　修改 `LAYOUT["input_lanes"]` 的纵坐标，并同步调整括号跨度与省略号位置。
- **改变拓扑**　先用 `LAYOUT["blocks"]` 布置阶段，再用 `LAYOUT["routes"]` 的折点连接对应端口。每条路径的最后两点决定箭头方向。若改变回路，还需同步移动加法器与缓冲器之间的连线，以及路由器内部的分支。
- **替换运算与时序**　在 `headings` 和 `packet-labels` 中更新模块名、操作数、结果与 II。按新架构的实际启动间隔填写 II。
- **调整版式**　使用 `PALETTE`、`FONTS` 和 `LAYOUT["canvas"]` 统一调整配色、字号及画布大小。可在生成的 SVG 中按模块组单独编辑文字、边框或连线。

# 共享向量的双点积累加通路 · Dual dot-product datapath

**论文来源**　*Jack of All Scales: A Versatile FPGA Tensor Block for MXFP Precisions*，FPL 2026，图 1，第 3 页。

**原图注**　“Fig. 1: Details of the Agilex-5 DSP floating-point tensor mode.”

**复刻指标**　1065 × 379 px，ink_iou = 0.9660，mae = 2.46。

## 适用原文场景 · When to Use

当段落需要解释一个 DSP 块如何用同一个广播向量同时计算 a·b 和 a·c，并分别累加两路结果时，可采用这种左右流向的双行结构。读者沿一行能追踪精度转换，跨行能看出哪些操作数共享、哪些寄存器和累加器独立。上方局部展开图用来说明一个 Dot10 单元内部的并行度。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 论文概念 | 视觉编码 | Python 入口 |
|---|---|---|
| 80 位输入向量 a 与 8 位共享指数 | 左侧 88b 总线进入同一个寄存器，随后分支到两行 | `operand_feed` |
| b、c 由内部乒乓寄存器级联供给 | 每行入口放置一对灰色寄存器，以浅蓝色多路选择器选出一路 | `operand_feed`、`register` |
| a·b 和 a·c 均为十路点积 | 两行各有一个 Dot10 圆形节点；虚线将上方节点关联到十个乘法符号和一条求和带 | `draw_lane`、`expansion` |
| 定点点积转换成 FP32 后累加 | 每行按数据流顺序连接 FXP to FP32、寄存器和加号节点 | `draw_lane` |
| 两个 FP32 结果及专用累加链 | 红、蓝各对应一路，输出箭头、回送线和边界端口使用同色 | `feedback`、`draw_lane`、`PALETTE` |

## 可迁移改造点 · Adaptation Guide

- **点积宽度**　修改 `LAYOUT["multiplier_centers"]`，同步调整 `draw_lane` 的 Dot10 标签及 `expansion` 的展开框宽度。
- **操作数和精度**　在 `operand_feed` 中更新总线位宽、寄存器组与分支。在 `draw_lane` 中更新转换器和输出标签。
- **流水级和累加链**　用 `LAYOUT["lanes"]` 设置运算单元的位置。增减流水级时，同时调整 `draw_lane` 的寄存器与箭头，并在 `feedback` 中将回送线接到对应的选择器。
- **版式与配色**　用 `LAYOUT["frame"]` 和 `LAYOUT["canvas"]` 调整外框与画布；用 `PALETTE` 和 `FONTS` 统一通路颜色和标签字体。

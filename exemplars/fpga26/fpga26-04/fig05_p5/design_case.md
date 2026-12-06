# 平衡流水加法树 · Balanced pipelined adder tree

**出处 / Source**　*KANELÉ: Kolmogorov-Arnold Networks for Efficient LUT-based Evaluation*，FPGA ’26，图 5，第 5 页。

**图注 / Caption**　“Figure 5: Balanced, pipelined adder tree for computing one neuron activation with 𝑛𝑎𝑑𝑑= 2.”

**复刻指标 / Fidelity**　1058 × 851 px，ink_iou = 0.9163，mae = 1.83。

## 适用原文场景 / When to Use

当段落需要同时说明“哪些值相加”和“结果在哪一拍被寄存”时，可将数据依赖从上向下展开。本例中，四路查表结果先两两求和，再合并为一个神经元的激活值。读者沿任一路径都能看到相同的加法深度和寄存位置。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | 对应绘图结构 |
|---|---|---|
| 第 *i* 层提供四路输入 | 上方虚线框内的四个橙色节点分别连接查找表 | `layer()`、`node()`、`lookup-lane-*` |
| LUT-based evaluation | 每路 LUT 用分格矩形表示，下方带黄色时钟三角的 FF 锁存结果 | `lut()`、`register()` |
| 平衡加法树计算一个激活值 | 成对的箭头汇入绿色加号节点，四条数据路径经两级归约合为一条 | `LAYOUT['stages']`、`reduction-stage-*` |
| 流水级延迟 | 三排寄存器各对应右侧一支蓝色箭头和一个 “1 cycle” 标签 | `register()`、`cycle-delays` |
| 输出与下一层输入格式一致 | 末级寄存器连向第 *i* + 1 层的橙色节点。正文补充说明，树末端对和进行量化与饱和处理，训练时也考虑这两步。图中用一条连线概括这一交接。 | `output-layer` |

## 可迁移改造点 / Adaptation Guide

- **改变输入路数与树深。** 在 `LAYOUT` 中同步编辑 `inputs`、`input_taps` 和 `stages`。每级记录加法器横坐标、加法器中心高度和寄存器顶边高度。当前连线规则将相邻两路配对，适合输入路数为 2 的幂的二叉树。
- **改变时序或器件。** 用 `timing_y` 将周期标注对齐到新的寄存级，用 `lut_cells` 调整查表符号的分格数。若某级延迟不同，在 `cycle-delays` 组内改写相应标签。
- **复用版式。** 在 `PALETTE` 和 `FONTS` 中统一修改配色与字体。`page_fragment()` 保留了参考截图上缘的文字和横线。独立排版时可省去该调用。

# 核心框图与交叉阵列放大图 · Core overview with crossbar detail

**论文来源**　*NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference*，FPL 2026，图 2，第 2 页。

**Figure caption**

> Fig. 2: Example ReRAM-based IMC dot product engine performing VMM: I = V × G. V1, V2 and V3 are input voltage vector applied to each row. I1, I2 and I3 are resultant current accumulated in each column.

**复现指标**　1000 × 417 px，ink_iou = 0.9985，mae = 2.97（RGB 通道范围 0–255）。

## 适用原文场景 · When to Use

当一个段落既介绍计算核心的组成，又要解释矩阵运算如何落实到器件上时，可采用这种双尺度图。左图让读者定位阵列、ADC 和累加器；右图让读者沿一列追踪各行对同一个点积的贡献。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 论文中的概念或关系 | 图上的读法 | 对应绘图结构 |
|---|---|---|
| 核心内的阵列执行 I = V × G | 左图绿色方框内写出运算，两条虚线将它连接到同底色的器件详图 | `analog-multiply`、`magnification-guides`、`crossbar-detail` |
| 输入向量逐行施加 | 橙色 DAC 接入水平导线，V1 至 V3 标明每行的输入电压 | `draw_detail()` 中的 `Row` 与行分组 |
| DNN 权重以 ReRAM 电导存储 | 每个斜置矩形标出一项电导，两端蓝点表示行线与列线上的接点 | `draw_cell()` 生成的电导分组 |
| 一列输出一个点积 | 顺着第一列读出 G11、G12、G13，底端 I1 对应 V1 × G11 + V2 × G12 + V3 × G13 | `Column`、`crossbar-wires` 与列末端的电流标注 |
| 位切片产生的部分结果经累加重建输出 | 蓝箭头将阵列输出送入 ADC，折线箭头指向累加器，绿箭头再指向输出缓冲区 | `adc-array`、`core-dataflow`、`accumulation` 与 `output-buffer` |

## 可迁移改造点 · Adaptation Guide

- **改阵列规模**　增删 `LAYOUT["rows"]` 和 `LAYOUT["cols"]` 中的记录。行记录控制 DAC、行线和电导位置，列记录控制列线、箭头和输出标注。扩容时同步调整 `detail`、`canvas` 与图例位置。
- **换核心架构**　在 `LAYOUT["blocks"]` 中调整模块名称、边框和标签锚点，在 `draw_core()` 中重排数据流箭头与放大引线。
- **换器件或索引约定**　在 `draw_cell()` 中替换电导符号和编号。原图采用“列号在前、行号在后”，改编号时应同步更新点积示例。
- **改配色与字体**　通过 `PALETTE` 调整信号、节点和背景色，通过 `FONTS` 调整标题、变量及图例字体。

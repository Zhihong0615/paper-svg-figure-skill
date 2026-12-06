# DSP 对照表与脉动阵列局部放大图 / DSP comparison with a PE detail view

**论文来源 / Source**　*Jack of All Scales: A Versatile FPGA Tensor Block for MXFP Precisions*，FPL 2026，第 7 页，图 5。复刻范围为所给裁图，包含图上方的 DSP 对照表。

**原图图注 / Caption**　“Fig. 5: Illustration of the systolic array and processing element.”

**复刻指标 / Final metrics**　1066 × 780 px，ink_iou = 0.9429，mae = 2.03。

## 适用原文场景 / When to Use

当论文同时讨论阵列规模、单元内并行度和硬件实现结果时，可以用这种组合图。读者可沿虚线从一个 PE 进入其内部，观察输入如何送入多路点积，再回到表中查看特定精度和 DSP 方案对应的资源与吞吐量。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应代码 |
|---|---|---|
| 两个矩阵的形状为 N × k 和 k × (N × D)，实验逐步增大 N | 二行二列 PE 示意阵列的重复结构，左侧和底部的 N 尺寸箭头标出两个扩展方向 | `draw_array`、`LAYOUT["array_x"]`、`LAYOUT["array_y"]` |
| k = 32，是一个 MXFP 块的元素数 | 浅蓝色 k 输入块位于行首和列顶，红、蓝箭头分别表示沿行和沿列的数据流 | `draw_array`、`PALETTE` |
| D 是每个 PE 计算的 32 元素点积数 | 顶部 D 箭头跨越一组输入块；虚线关联的放大框内以三个粉色 Dot K 单元示意多路点积，底部括号汇集输出 | `DOTS`、`REGISTERS`、`draw_detail` |
| 裁图中的基线 DSP 和所提 DSP 在五种格式下的实现结果 | 格式逐行对齐，两组表头按相同顺序列出 ALMs、DSPs、D、TFLOPS，所提方案的 E5M2 行以灰底标出 | `ROWS`、`draw_table` |

## 可迁移改造点 / Adaptation Guide

- **更换比较对象**　修改 `ROWS` 的格式名与两组指标，并同步调整 `draw_table` 的组标题、列标题及强调行。增减行列时，更新 `LAYOUT` 的列中心、行基线与表格边界。
- **改变并行度**　在 `draw_array` 中调整每组 k 输入块的数量与 D 箭头跨度。在 `draw_detail` 中配套调整 `DOTS`、`REGISTERS`、总线和端口，使每路点积都能沿箭头追到对应输出。
- **调整版面与样式**　用 `LAYOUT["panel"]` 设置放大框位置和大小，并同步移动内部元件与虚线端点。`PALETTE` 和 `FONTS` 控制配色与主要字体。

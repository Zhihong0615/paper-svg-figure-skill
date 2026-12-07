# 加速器总览与双局部放大图 / Accelerator overview with two detail views

**论文**　*HAP: Efficient Quantization Harnessing Adaptive Precision for DNN Hardware Acceleration*，DAC 2026，p. 4。  
**原图注**　“Figure 5: HAP architecture overview.”  
**复现指标**　781 × 397 px，ink_iou = 0.9945，mae = 3.34（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当论文既要交代硬件模块之间的数据流，又要解释一项调度决策如何影响计算时，可采用这一构图。HAP 在每个子矩阵内重排激活组，使一次迭代中的 L 个精度尽量接近。读者可先沿左图追踪缓冲区与阵列的连接，再分别查看右上用于匹配的寄存器条目和右下执行运算的 PE。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码及代码位置 |
| --- | --- |
| 控制器、重排引擎、SRAM 与阵列协同工作 | 左侧灰框划定整机范围。权重从上方、激活从左侧进入蓝色 PE，结果向下写入输出缓冲区。见 `array_overview()`。 |
| RE 在子矩阵内重排激活组，使并行精度接近 | 黄色 Reorder Engine 邻接绿色 Precision Buffer。灰色虚线从 RE 展开到右上调度细节，见 SVG 组 `detail-leaders`。 |
| 每个子矩阵配有一个含 R 个条目的寄存器页 | `register_page()` 用堆叠页和 × L 表示重复结构。页内两列之间的省略号与 × R 表示条目重复，四行依次列出有效位、精度、权重地址和激活地址。 |
| Dispatcher 检测到匹配或例外时返回重排后的地址与精度 | Dispatcher 与寄存器页同处金色边框内。深蓝字段表示匹配所需的标记，浅蓝字段保存对应地址。 |
| 阵列取数并执行计算 | 第二组虚线从一个 PE 连到右下蓝框。`processing_element()` 展开输入门、求和、受 Offset 控制的移位以及累加反馈路径。 |

## 可迁移改造点 / Adaptation Guide

- **改阵列规模**　调整 `LAYOUT` 中的 `pe_columns`、`pe_rows`、`pe_size` 和面板边界。显示行列数变化时，同步调整总线端点、行列位置微调量、省略号和倍数标注。
- **改调度元数据**　替换 `FIELDS` 中的字段名。若字段数变化，在 `register_page()` 中同步修改行高、标签宽度、颜色分界及页高。
- **改执行单元**　在 `processing_element()` 中替换运算符与反馈连线，保留与总览中对应 PE 的虚线连接。用 `PALETTE` 和 `FONTS` 统一两种尺度下的视觉样式。

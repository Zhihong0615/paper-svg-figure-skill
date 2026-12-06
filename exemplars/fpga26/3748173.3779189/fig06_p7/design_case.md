# 标量引擎数据流与分级资源共享 | Scalar-engine dataflow and resource sharing

**来源**　Jindong Li 等，*Hummingbird+: Advancing FPGA-based LLM Deployment from Research Prototype to Edge Product*，FPGA 2026，图 6，第 7 页。

**原图图注**　“Figure 6: Overview of the scalar engine and the resource sharing optimizations.”

**复刻结果**　2131 × 528 px，ink_iou = 0.9731，mae = 4.04。相同尺寸下，93.69% 的像素在每个 RGB 通道上的误差均不超过 15。

## 适用原文场景 | When to use

当论文先交代数据依次经过哪些计算模块，再解释哪些算术单元可以分时复用时，适合采用这一图式。读者可从左图追踪一条具体路径，再在中表找到对应算子的资源需求，最后用右侧数量和电路核对共享的效果与实现。

## 原文语义 → 视觉元素映射表 | Text-to-visual mapping

| 原文概念或图中证据 | 视觉编码 | Python 入口 |
|---|---|---|
| GEMV 的 DOT、AXPY 定点结果先反量化为 FP16 | 顶部 GEMVEngine 分支接入两个蓝色 Dequant 模块 | `BLOCKS`、`dataflow()` |
| 专用流水线执行归一化、Softmax 等特殊函数 | 分立算子框和带方向的正交连线表示模块依赖；A–P 与正文的互连说明对应 | `dataflow()`、`wire()` |
| 动态量化后回写激活缓冲区，供下一轮矩阵乘使用 | 底部 Quant 和外围回路线将缓冲区纳入同一数据通路 | `BLOCKS`、`dataflow()` |
| 各算子对乘、加、累加等单元的需求不同 | 中表每行对应一个算子，有需求的资源用色块、名称和数量表示 | `OPERATORS`、`RESOURCE_COLORS` |
| 时间占用分析支持两级共享 | 右侧三列保持资源顺序，以 MUL 的 12 → 9 → 6 等数量变化显示收益 | `STAGES`、`sharing()` |
| 多路输入共用一个 FP16 运算单元 | 右下分开绘制 valid 与 data 信号，用编码器、选择器、寄存器和 FP16 IP 表达控制与数据路径 | `circuit()` |

## 可迁移改造点 | Adaptation guide

- 更换架构时，先在 `BLOCKS` 中设置模块名、矩形、填色和标签位置，再在 `dataflow()` 中更新连线端点、箭头方向和正文引用字母。
- 比较新算子时，编辑 `OPERATORS` 的资源清单和 `OPERATOR_INSETS` 的标签缩进。新增资源类型时，同步设置 `RESOURCE_COLORS` 和 `RESOURCE_INSETS`，让中表与右侧统计使用一致的编码。
- 更换共享策略时，修改 `STAGES` 的阶段名称与资源计数，并按实际增减情况调整 `sharing()` 的箭头。若仲裁或延迟对齐机制改变，同时更新 `circuit()`。
- 用 `LAYOUT` 调整画布、面板和表格间距，用 `PALETTE`、`FONTS` 调整配色与字体。所有标签保留为 SVG 文本。

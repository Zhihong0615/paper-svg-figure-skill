# 模型执行路径与硬件对策配对图 / Model execution and hardware responses

**论文来源 / Source**　*SkipOPU: An FPGA-based Overlay Processor for Large Language Models with Dynamically Allocated Computation*，FPL 2026，图 1。

**原图注 / Caption**

> Fig. 1. (a) The framework of SkipGPT models. (b) Challenges in SkipGPT computation, and the corresponding solution in SkipOPU.(DMA: Direct Memory Access, NPE: Nonlinear Processing Engine)

**复刻验证 / Verification**　1822 × 1015 px；ink_iou = 0.9475，mae = 3.87。逐像素最大通道误差在 15 以内的比例为 93.21%。

## 适用原文场景 / When to Use

当论文先交代模型如何按 token 决定执行哪些子模块，再解释这种动态行为给加速器带来哪些开销时，可使用此图式。左图回答第 4 页的执行顺序问题：router 在何处求值、旁路在何处重新汇入主路径。右图对应第 2 页的硬件挑战概述，每项对策都配有可读出的变化，例如运算重叠、算术单元重组或访存连续性改善。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念 | 图中如何读出该概念 | Python 绘图入口 |
|---|---|---|
| 每层的 token 路由 | 两个 Router 分别位于 MHA 和 FFN 之前，旁路箭头接到各自的 Residual；N 与大括号标出重复层 | `framework()` |
| 条件执行的子模块 | 中央流程的橙色 MHA、粉色 FFN 与同色展开框相连，框内给出张量和算子 | `attention()`、`ffn()` |
| 非线性运算耗时 | DMA、PE、NPE 各占一行；从左到右比较色块位置，可见拆分后的 reduction 和 element-wise 运算与主计算重叠 | `scheduling()` |
| 混合精度开销 | 从带 cast 的 DSP 路径过渡到 DSP overpacking、BFP 转换和加法树；红字标明图中报告的 LUT 降幅 57% | `hybrid_precision()` |
| 跳过的 token 造成不规则 KV 访问 | 青色和灰色区分两类 token。左侧交错存放打断突发访问；右侧集中排列并用片上传输箭头连接缓存，标注带宽 1.6× | `memory()` |

## 可迁移改造点 / Adaptation Guide

- **更换工作负载**　先修改 `framework()` 里的模块顺序和旁路端点，再用 `attention()`、`ffn()` 的位置绘制新模块的内部结构。主路径中心由 `LAYOUT['flow_x']` 控制。
- **改写挑战和对策**　在 `CHALLENGES` 中填写标题与两行症状，在 `SOLUTIONS` 中按行填写普通文字、红色强调词和后续文字。同步更新相应硬件图中的运算、箭头与结果数值。
- **替换硬件证据**　时间重叠用 `scheduling()` 中色块的横坐标和宽度表示；算术拓扑用 `dsp()`、`adder()`、`wire()` 组合；存储分布用 `memory()` 中的列颜色序列表示。
- **调整版式**　用 `LAYOUT` 设置画布和卡片宽度，用 `PALETTE`、`FONTS` 统一颜色与字族。各子图拥有命名 SVG 分组，便于在矢量编辑器中整体移动。

# 分块非线性处理引擎的数据通路图 · Tiled nonlinear engine datapath

**论文**　*SkipOPU: An FPGA-based Overlay Processor for Large Language Models with Dynamically Allocated Computation*，FPL 2026，图 5，第 13 页。

**原图注**　“Fig. 5. The micro-architecture of nonlinear processing engine(NPE).”

**复现指标**　1823 × 990 px，ink_iou = 0.9912，mae = 2.95（RGB 通道取值 0–255）。

## 适用原文场景 · When to Use

当段落介绍一个处理引擎如何支持多种非线性运算，而且读者需要沿数据通路追踪中间值时，可采用此图式。读者先选择运算色带，再沿箭头查看向量在哪一级归约为标量、结果存入哪个缓冲区，以及多个运算在哪里复用硬件。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

所给正文片段引出 NPE 微架构。下表中的具体模块与信号取自图 5 的标注。

| 语义或图中标注 | 视觉编码 | Python 实现 |
|---|---|---|
| RMSNorm、Softmax、SwiGLU、ROPE | 四条横向色带定位各运算，跨带模块保留其实际覆盖范围 | `LAYOUT['lanes']` |
| Vector / scalar dataflow | 蓝色箭头跟踪向量，橙色箭头跟踪标量；右侧图例给出读法 | `draw_wires()`、`route()` |
| Reduction Unit 1 / 2 | 两次实例化相同的淡黄色模块，展开 ALU 树、FIFO 与完成信号 | `reduction()` |
| FIFO1 / FIFO2、μ / σ / γ MEM、ROT MEM | 矩形网格和叠层表示存储，名称和端口方向区分用途 | `memory()`、`mem_stack()` |
| 指数计算及算术节点 | 青色模块标出指数单元的输入 a 与输出 eᵃ，圆形符号标出沿途的算术操作 | `exponential-unit` 组、`operator()` |
| share | 红色虚线连接复用位置，例如 ROPE 与 RMSNorm 的乘法节点 | `shared-resources` 组 |

## 可迁移改造点 · Adaptation Guide

- **替换运算集合。** 在 `LAYOUT['lanes']` 中设置色带范围，在 `draw()` 中同步更新名称与坐标。用 `PALETTE` 和 `FONTS` 统一颜色与字体。
- **替换计算链。** 按新硬件的输入、输出和中间值调整 `draw_wires()` 的折点与终点。用 `operator()` 放置算符，用 `reduction()` 重复放置同构归约模块。
- **替换存储和复用关系。** 通过 `memory()` 的行列数、层数和偏移调整存储图标。在 `shared-resources` 组中连接实际复用的端点；单独调整 `rope()` 可替换旋转位置编码子图。

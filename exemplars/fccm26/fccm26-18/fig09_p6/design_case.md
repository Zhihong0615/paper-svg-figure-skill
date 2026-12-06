# 三种执行策略的算子与存储对照 / Execution strategy comparison

**论文来源**　*LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs*，FCCM 2026，图 9。

**Original caption**

> Fig. 9. (a) Dataflow execution: centroid search cannot be pipelined across tokens, and repeated codebook reloading induces pipeline stalls. (b) Sequential execution: excessive memory resources are allocated to the attention block, which degrades linear projection throughput. (c) Hybrid execution: enables full token-level pipelining while minimizing memory footprint, allowing parallel table lookup and preserving high projection throughput.

**复刻指标**　1084 × 467 px，ink_iou = 0.9552，mae = 3.28（RGB 通道范围 0–255）。

## 适用原文场景 / When to Use

当论文比较同一算子链的多种硬件调度策略，并将吞吐差异归因于遍历维度、缓冲区或访存端口时，可采用这一构图。三栏对齐让读者先辨认共同的计算任务，再通过局部展开图追踪停顿发生的位置，以及混合方案如何消除停顿。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| 纯数据流为各算子分配独立模块，通过 FIFO 传递部分结果 | 左栏将投影、QKᵀ、Softmax、AV 纵向排列，绿色箭头表示流式传输 | `dataflow()`、`attention()`、`arrow()` |
| 沿 hidden dimension 迭代时，码本变化使质心搜索停顿 | 虚线引出三行输入与码本，红色引线分别指向输入列和码本列 | `LAYOUT['rows']`、`hidden-dimension-detail` 分组 |
| 顺序执行时，注意力计算占用片上存储及端口，限制投影查表吞吐 | 中栏合并 QKᵀ 与 AV，较高的黄色 Buffer 和红字指出资源争用；缓冲区面积作定性示意 | `sequential()`、`block()` |
| 混合执行沿序列维度处理多个 token，使质心搜索流水化 | 右栏将三个输入横向并列，共用一个蓝色码本，横向箭头标出遍历方向 | `LAYOUT['token_columns']`、`sequence-dimension-detail` 分组 |
| 投影输出以数据流送往注意力模块，减少注意力缓冲需求 | 右栏保留投影缓冲区，下方恢复独立注意力模块和绿色流式箭头 | `hybrid()` 复用 `attention()` |

## 可迁移改造点 / Adaptation Guide

- 更换硬件任务时，在 `attention()` 中修改共用算子链，并在三个面板函数中更新调度顺序、缓冲位置和引线终点。
- 比较其他遍历顺序时，调整 `rows` 和 `token_columns` 的数量与间距，使重复数据和共享数据的位置关系符合原文。
- 调整版式时，先改 `LAYOUT` 中的画布尺寸及各栏模块的水平边界，再移动局部展开图。`PALETTE` 控制模块与传输类型的配色，`FONTS` 和 `label()` 控制可编辑文字。

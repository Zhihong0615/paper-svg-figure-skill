# 并行计算引擎的数据通路 · Parallel compute-engine datapaths

**论文**　*ARMOR: Robust and Efficient CNN-Based SAR ATR through Model-Hardware Co-Design*，FPL 2026，图 4。  
**原图注**　“Fig. 4. Convolution, max-pooling and GEMM compute engines.”  
**复刻指标**　1603 × 961 px，`ink_iou = 0.9896`，`mae = 2.48`。

## 适用原文场景 · When to Use

当论文需要解释多个硬件引擎如何完成不同算子，并说明每周期的并行度来自哪些硬件副本时，可使用此图式。读者沿箭头追踪一次运算，再通过重叠的处理单元（PE）理解多个输出通道如何同时工作。本文的卷积与池化共享通道并行度，但窗口内分别执行乘加与取最大值，因此两者保留相似的输入、归约与输出布局。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 卷积从输入行缓存和权重／偏置缓存取数 | 上方两条独立输入箭头进入互连网络，分支送入多个 PE | `convolution()`、`buffer()` |
| 每个 PE 含 K × K 个乘法器，Nₚₑ 个 PE 并行计算输出通道 | 一张紫色平面内重复排列乘法器，错位叠放的平面表示 PE 副本；每个平面的乘积进入绿色加法树 | `multiplier()`、`multiplier_layers`、`reduction()` |
| 最大池化每周期接收 Nₚₑ 路输入，每个比较器树把一个 Kₘ × Kₘ 窗口归约为一个最大值 | 左下从输入缓存、循环展开到比较器树；每级节点减半，叠层表示并行窗口 | `pooling()`、`reduction()` |
| 图注中的 GEMM 引擎及图中的 MAC 单元 | 输入与权重分别从左、上两侧进入蓝色阵列；右侧图例展开乘法与加法的连接 | `gemm()`、`legends()` |
| 各引擎产生输出数据 | 统一使用含数据块和省略点的黄色宽箭头 | `stream()` |

## 可迁移改造点 · Adaptation Guide

- **改变并行度。** 在 `LAYOUT` 中调整 `multiplier_layers` 和 `adder_layers` 的配对位置，同时移动对应的互连分支。叠层数量是示意值，实际 Nₚₑ 可受资源上限约束。
- **改变窗口或阵列规模。** 修改 `multiplier_grid`、`gemm_grid` 与 `grid_pitch`，并按新行列数调整底板尺寸和总线端点。`reduction()` 中的层级定义控制八个输入如何逐级合并。
- **改变模块与图例。** 在三个引擎函数内替换缓存、端口和标签，复用 `route()`、`node()` 与 `stream()`。配色和字体分别由 `PALETTE`、`FONTS` 控制，图例随算子同步修改。

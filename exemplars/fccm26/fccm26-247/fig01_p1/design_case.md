# 并列数据通路与吞吐量对照 · Datapath and throughput comparison

**论文来源**　*TransDot: An Area-efficient Reconfigurable Floating-Point Unit for Trans-Precision Dot-Product Accumulation with Emerging AI Formats*，FCCM 2026，图 1。

**原图图注**　“Fig. 1: Throughput comparison among FP32 scalar FMA, FP8 packed SIMD FMA, and FP8-to-FP32 trans-precision FMA, with and without native dot-product accumulation (DPA) support.”

**复现指标**　1083 × 455 px，ink_iou = 0.9556，mae = 3.91。

## 适用原文场景 · When to Use

当论文需要解释“相同端口带宽为何产生不同吞吐量”时，可让读者沿每列的数据流从输入读到输出。本例中，第三、四列都输出一个 FP32 结果。第四列的红色加法树展示四个低精度乘积如何先归约，再与 FP32 输入相加，从而解释底栏从 1 到 4 op/cycle 的变化。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 入口 |
|---|---|---|
| FP32 标量 FMA 基线 | 三个 32 位输入、一个乘法器、一个加法器、一个 FP32 输出，底栏为 1 op/cycle | `scalar()` |
| 打包 FP8 SIMD | 每个 32 位输入拆为四条 8 位支路，重叠圆表示并行算子，四条 FP8 输出对应 4 op/cycle | `packed()`、`lanes()`、`stack()` |
| 无原生点积支持时，跨精度执行未充分利用输入带宽 | 两路乘数输入各只有一条 8 位支路接入乘法器组，FP32 累加后输出，底栏为 1 op/cycle | `mixed()` |
| 原生 DPA 将四个乘积归约为一个高精度结果 | 两组四路 FP8 输入接入乘法器组，三个红边加法节点组成两级归约树，最终仍为单路 FP32 输出 | `dot_product()`、`PALETTE["highlight"]` |
| 在相同带宽条件下比较吞吐量 | 总线斜杠旁的数字标注位宽，所有列底部采用同一 op/cycle 单位 | `slash()`、`port()`、`PANELS` |

## 可迁移改造点 · Adaptation Guide

- **换运算或吞吐量**　修改 `PANELS` 的表达式、每周期操作数和 FPU 边界。让底栏计数与接入的支路和运算定义一致。
- **换精度或并行度**　在相应数据通路函数中同步调整端口标签、位宽、`lanes()` 的横坐标列表和 `stack()` 的算子中心。若改变归约规模，还需重新连接各级加法节点。
- **换版面**　通过 `LAYOUT` 调整画布、列界及标题栏和底栏高度。内部通路使用像素坐标，移动列时应同步平移其算子与连线。`PALETTE` 和 `FONTS` 控制配色与字体。

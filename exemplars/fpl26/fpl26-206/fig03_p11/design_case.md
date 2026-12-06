# DSP 位域打包对照图 · DSP bit-field packing comparison

**论文来源**　*SkipOPU: An FPGA-based Overlay Processor for Large Language Models with Dynamically Allocated Computation*，FPL 2026，Fig. 3。

**原图图注**　“Fig. 3. Comparison between differences DSP packing techniques for FP16 fraction multiplication, where 𝑤,𝑢0,𝑢1 represents the significand of input and weights in FP16 format.”

**复刻测量**　1821 × 615 px，ink IoU **0.9330**，MAE **4.06**。各通道误差均不超过 15 的像素占 **93.66%**。

## 适用原文场景 · When to Use

当论文论证“同一个 DSP 如何容纳两个尾数乘积，以及重叠后如何恢复所需位段”时，读者需要逐位核对输入、部分积和输出。左上给出标准布局，左下展示复用加法通路时的重叠区，右侧为截断和 C 端口信息注入留出独立的推导空间。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 可核对的视觉编码 | 代码入口 |
|---|---|---|
| 两个尾数与共享乘数 | 蓝色沿各行追踪 u₁，绿色追踪 u₀，黄色标识 w 及其相关修正项 | `PALETTE`、`FIELD_STYLES` |
| 标准打包 | A 行用白色零字段隔开两个尾数；P 行并列显示两个完整乘积的 [21 : 0] 切片 | `standard()` |
| 加法通路恢复结果 | 乘积行标出 7 位重叠区，C 行在相同横坐标放置所需低位，红斜线标明闲置位段 | `overpacking()` |
| 截断与 C 端口信息注入 | (D − A) × B 行显示 5 位重叠。虚线框内按列对齐修正项，框下 P 行显示最终保留的位段 | `truncation()`、SVG 组 `information-injection` |
| 输出位边界 | bit 47、bit 38、bit 20 三条竖向导线与 P 行字段左缘对齐 | `guide()` |

## 可迁移改造点 · Adaptation Guide

1. 在三个面板函数中修改 `row()` 的字段列表。每个字段给出右边界、样式和公式，可选字号。左边界承接前一字段。修改位宽时同步更新边界、切片文本和位号导线。
2. 用 `LAYOUT` 调整画布、行高和各行纵坐标。保留乘积行、修正行和输出行之间相同位边界的横向对齐。
3. 用 `FIELD_STYLES`、`PALETTE` 与 `HATCH_PHASE` 调整位域填色、边框和斜纹起点。`FONTS` 控制字体，`label()` 将公式里的 `_0`、`_1` 排为可编辑下标。

# 多 GPU 吞吐量与并行效率 · Dual-axis scaling plot

**论文来源**　*CXL-SpecKV: A Disaggregated FPGA Speculative KV-Cache for Datacenter LLM Serving*，FPGA ’26，第 9 页 §4.5.1，图 5。

**原图图注**　“Figure 5: Multi-GPU throughput scaling for LLaMA-2 70B. CXL-SpecKV achieves 87% parallel efficiency at 8 GPUs.”

**复现指标**　1017 × 632 px，ink_iou = 0.9331，mae = 0.96。代码中各点的数值由原图位置估读，论文对 8 卡效率的报告值以图注为准。

## 适用原文场景 · When to use

当实验段落同时讨论“增加设备后总吞吐量提高多少”和“距离理想线性扩展还有多远”时，可用同一条设备数量轴对齐这两个问题。本例固定 LLaMA-2 70B，从 1 卡扩展至 8 卡。读者可沿实线比较两个系统的 tokens/s，再沿虚线读取各自的并行效率。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文概念 | 视觉编码 | 对应代码 |
|---|---|---|
| LLaMA-2 70B，1 至 8 张 GPU | 标题标明固定模型，横轴按数值间距放置 1、2、4、8 四档 | `LABELS`、`LAYOUT["gpus"]`、`gpu_x()` |
| CXL-SpecKV 与 GPU-Only 的吞吐量 | 金色圆点与天蓝色方块分别连成实线，共用左轴 tokens/s | `SERIES` 的两个 throughput 条目、`throughput_y()` |
| 理想线性扩展 | 灰色点线给出相同卡数下的参考吞吐量 | `SERIES` 的 ideal 条目 |
| 并行效率，尤其是图注报告的 8 卡 87% | 橙色上三角表示 CXL-SpecKV，浅蓝色下三角表示 GPU-Only。按右轴百分比读取虚线末端 | 两个 efficiency 条目、`efficiency_y()`、右上图例 |

## 可迁移改造点 · Adaptation guide

- 替换 `LABELS` 中的模型、资源名称和单位。在 `LAYOUT` 中设置资源数量和横轴步距，并让 `SERIES` 中每组测量值与资源档位一一对应。
- 用新实验的基准吞吐量定义 ideal 序列。按新数据范围更新 `throughput_step`、`efficiency_max` 以及 `axes()` 中的刻度范围。
- 在 `PALETTE`、`FONTS` 中统一修改配色和字体。若方法名称变长，可调整 `legend()` 中的图例宽度和文字起点。

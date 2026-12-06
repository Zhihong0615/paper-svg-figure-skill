# 双板卡共享对数纵轴吞吐量曲线 · Faceted throughput curves

**Source** — *Cocotb-PYNQ-PR: From Co-Simulation to Deployment — A Unified DFX Framework for PYNQ*, FPL 2026, Fig. 7, p. 8.

**Original caption**

> Fig. 7. End-to-end reconfiguration throughput vs. partial-bitstream size (solid: Z1, dashed: KV260). Throughput rises with bitstream size as fixed overheads amortize; the integrated ICAP path is the high-throughput option.

**Replica verification** — 1068 × 828 px, ink_iou **0.8981**, mae **1.20** on the 0–255 RGB scale. 原图裁片中两个面板均显示实线，复刻保留此样式。顶部残留文字属于页面裁切内容。

## 适用原文场景 · When to use

当一段实验分析同时讨论负载大小、硬件平台和传输路径时，可用并排面板回答两个问题：在同一块板上，哪条路径吞吐量最高？随着比特流增大，同一路径的增益是否逐渐变小？图中的 ICAP 曲线支持较大负载摊薄固定开销的解释，PCAP (PYNQ) 的离散测点则保留了局部波动。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| Z1 与 KV260 | 并排面板，各自使用线性横轴，共享纵向标度 | `LAYOUT['panels']`、`panel()` |
| Partial-bitstream size (MB) | 横向位置表示大小，面板下方给出各自刻度 | `SERIES[board]['x']`、`ticks` |
| End-to-end throughput (MB/s) | 纵轴以十为底，等高间隔代表相同倍率 | `log_origin`、`decade` |
| PCAP 的两种软件路径 | 蓝色圆点表示 PYNQ，绿色方块表示 fpga_manager | `METHODS`、`marker()` |
| ICAP 时钟频率 | 三角形统一表示 ICAP，红、橙、紫区分 100、200、400 MHz | `PALETTE`、`METHODS` |
| 固定开销摊薄与增益趋缓 | 同一条件的测点用折线连接；读者沿线观察斜率变化 | `SERIES`、`panel()` |

## 可迁移改造点 · Adaptation guide

- 替换实验数据时，先将每个面板的 MB 值线性映射为横坐标。吞吐量 `v` 的纵坐标为 `log_origin - decade * (log10(v) - 1)`。当前 `SERIES` 保存的是从裁片量得的显示坐标。
- 增减方法或频率时，同步修改 `METHODS` 的名称、符号与图例坐标，更新 `PALETTE`，并在对应板卡下加入测点。
- 更换图幅时，调整 `LAYOUT` 的画布和面板边界，以及 `panel()` 中的刻度。新制论文插图可移除 `page-text-fragment` 组与其裁切定义。

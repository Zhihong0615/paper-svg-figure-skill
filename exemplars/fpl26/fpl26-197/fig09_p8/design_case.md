# 容量对比与配置标注 · Grouped capacity bars with configuration labels

**论文来源**　*Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs*, FPL 2026, Fig. 9, p. 8.

**原图图注 / Caption**

> Fig. 9: COMET connection capacity relative to path jitter. Npaths is 8. Nways is 2. Link bandwidth is 400 Gbps. Maximum RTT is 25 ms. Drop rate is 10−3.

**复刻指标**　845 × 430 px，ink_iou = 0.9538，mae = 2.14（RGB 取值范围 0–255）。

## 适用原文场景 / When to Use

当论文逐档改变一个实验条件、比较两种设计的容量，并用硬件配置解释容量变化时，可用并排柱结合局部标注。在 0.5 ms 抖动下，COMET Cache 仅需 32 个 sets 即达到图中最高连接数。横向阅读能看到配置如何随抖动变化，同组比较则保留了 3.0 ms 处 Bitmap 柱略高的细节。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| Path jitter 的五个实验档位 | 横轴按档位等距排列，刻度给出实际 ms 值 | `DATA` 第一列，`center()` |
| COMET Cache 与 COMET Bitmap | 同组蓝柱在左、红柱在右，图例标明两者均为 400G | `SERIES`、`PALETTE`、`draw_legend()` |
| 最大并发连接数 | 共用零基线和线性纵轴，以柱高表示容量 | `DATA` 后两列，`y_at()` |
| 2-way cache 所需的 sets | 蓝柱上方标出 32、64、128、256、256，随柱顶定位 | `DATA` 第二列，`draw_series()` |
| 路径数、相联度、RTT 上限和丢包率 | 固定实验条件写入图注 | Caption |

## 可迁移改造点 / Adaptation Guide

用新实验数据替换 `DATA` 中的（档位、配置数、左柱容量、右柱容量）。本复刻的容量由原图柱高反推。更新 `SERIES` 与坐标标题以匹配新指标，按档位数调整 `PALETTE` 的两组色阶。改变量程时，同步调整 `LAYOUT["pixels_per_1000"]` 和网格、纵轴的刻度范围。通过 `LAYOUT` 控制组距和柱宽，通过 `FONTS` 调整字号。

# 双参数扫描分组柱状图 · Paired parameter sweeps

**来源 / Source**　*Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs*，FPL 2026，图 8，第 8 页。

**原图图注 / Caption**

> Fig. 8: Connection capacity relative to link bandwidth and RTT with MTU = 4 KiB and Jitter = 4 ms. (a) Maximum RTT = 25 ms. (b) Link Bandwidth = 400 Gbps. Drop rate = 10−3 is set for COMET Cache.

**复现指标 / Fidelity**　2124 × 518 px，ink_iou = 0.9242，mae = 3.02。柱高依据原图刻度反推，数值为近似值。

## 适用原文场景 / When to Use

当论文声称不同架构的容量由不同因素限制时，可用两个单变量扫描展示证据。本例固定 RTT 扫描带宽，再固定带宽扫描 RTT。读者可以在同一组内比较架构，也可以沿同色柱观察一种架构对参数变化的敏感度。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念或主张 | 视觉编码 | Python 参数 |
|---|---|---|
| 固定最大 RTT 为 25 ms，带宽从 100 Gbps 增至 1.6 Tbps | (a) 横轴用五个等距类别表示带宽档位 | `PANELS[0]["labels"]` |
| 固定带宽为 400 Gbps，RTT 从 5 增至 25 ms | (b) 横轴表示 RTT；两图纵轴均从零起，刻度步长分别为 390、130 个连接 | `PANELS[1]["labels"]`、`tick`、`tick_spacing` |
| 传统 Bitmap 受带宽时延积 BDP 限制 | 红柱随带宽和 RTT 增加而下降 | `bitmap`、`capacities` |
| COMET 两种方案受带宽抖动积 BJP 约束，Cache 在给定丢包率下比 COMET Bitmap 支持更多连接 | 蓝色 Cache 柱高于绿色 COMET Bitmap 柱；两者在 (a) 中下降，在 (b) 中保持水平 | `cache`、`comet` |
| SDR-RDMA 的容量取决于在途消息数和大小 | 1、4、8 条 128 MiB 消息分别用黄、橙、深橙表示；各系列跨组等高，组内依次降低 | `single`、`four`、`eight` |

## 可迁移改造点 / Adaptation Guide

1. 在 `PANELS` 中替换横轴标题、类别和容量矩阵。每行对应一个参数档位，每列遵循 `SERIES` 的顺序。为各面板设置合适的刻度步长，跨面板比较绝对高度时应统一比例。
2. 在 `SERIES` 中写入新方案名称，在 `PALETTE` 中指定相应颜色，并更新 `draw_legend` 的列分组。两个面板共用系列名称与颜色。
3. 用 `LAYOUT` 调整画布、柱宽、组距和图例位置，用 `FONTS` 调整层级。图注中列明每次扫描所固定的条件，使横轴趋势可解释。

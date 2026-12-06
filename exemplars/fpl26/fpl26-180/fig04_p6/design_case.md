# 置换网络与并行读写实例 · Permutation network and access example

**论文来源**　*FPGA Acceleration of Fully Homomorphic Encryption with Adaptive Key Switching*，FPL 2026，图 4，第 6 页。

**原图注 / Caption**

> Fig. 4. (a) Permute unit with an example of dp = 4; (b) Temporal permutation example with a stride 4 for 16-point (i)NTT

**复刻指标**　1082 × 431 px，ink_iou = 0.9315，mae = 3.28。

## 适用原文场景 · When to Use

当段落同时解释“哪些硬件负责置换”和“一次并行访问会取出哪些系数”时，可将数据通路和一个可逐项核对的索引实例并排。本文报告物理吞吐量为每周期 256 个系数，左图选用较小的 dp = 4 来展开交换级，右图用 16 个系数说明步长为 4 的访问。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| 两个蝶形空间置换网络，每个含 log₂(dp) 级 2 × 2 开关 | 左右红色虚线框各含两级开关。开关内点线表示可选通路，级间实线箭头表示布线 | `butterfly()` |
| 路由表保存开关配置位 | 两个灰色 Routing Table 方框分别向对应的交换网络给出向下控制箭头 | `LAYOUT["controllers"]` |
| AGU 产生访存地址，重排缓冲区完成跨周期置换 | 中央 AGU 指向黄色虚线区域，四个 Buffer 各承接一条数据通路 | `hardware()`、`LAYOUT["buffer_tops"]` |
| 16 点 (i)NTT 的并行写入与步长 4 读取 | 红框圈出首列 c[0]、c[1]、c[2]、c[3]，黄色斜框圈出 c[0]、c[4]、c[8]、c[12] | `LAYOUT["indices"]`、`memory()` |

## 可迁移改造点 · Adaptation Guide

- **替换置换实例**　在 `indices` 中填写新索引，再按实际并行访问集合调整 `memory()` 的列箭头和读写虚线框。对角线适用于本例中四个读取位置共线的排布。
- **调整并行度**　同步修改 `butterfly()` 的端口、交换级和级间连接，以及 `buffer_tops` 的通道数。`switch_banks` 控制两组空间网络的位置，`stages` 控制分区边界和标签。
- **统一版式**　用 `LAYOUT` 的 `size`、`frame`、`divider` 调整画布与分栏，用 `PALETTE`、`FONTS` 调整颜色与字体。

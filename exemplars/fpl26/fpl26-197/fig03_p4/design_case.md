# 多路径位图与条带推进 · Per-path bitmap advancement

**论文 / Source** — *Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs*，FPL 2026，Fig. 3，p. 4。

**图注 / Caption** — “Fig. 3: A 4-Path bitmap tracks packet arrival in a EC(4, 3) Setup. The 4th path is for transmitting parity packets.”

**复刻验证 / Fidelity** — 932 × 471 px，ink_iou = 0.9893，MAE = 3.40（RGB 通道值范围 0–255）。

## 适用原文场景 / When to Use

当论文需要解释“一个乱序到达的数据包写入哪一位，以及一次完成事件使各路径前进多少”时，把路径排成行，把连续条带排成列。本例选取四条路径的 eStripe 同为 10 的时刻。Stripe 10 宣告完成后，各行可跳过的连续已收包数量不同，因此新的 eStripe 分别为 14、12、12、12。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念 | 视觉编码 | Python 对应 |
|---|---|---|
| EC(4, 3) 包含三条数据路径及一条校验路径 | 四行等宽位图，Path 3 为校验路径 | `BITS`、`draw_row()` |
| 按路径记录连续条带的到达状态 | 1 表示已收，0 表示缺失；右侧空格延续窗口 | `BITS`、`LAYOUT["columns"]` |
| 各路径当前期望同一条带 | 蓝框贯穿首列，顶部标出 Stripe 10 | `STRIPE`、`active-stripe` 组 |
| 路径号与条带偏移共同确定写入位置 | 橙色箭头从 Pkt (11, 2)、Pkt (11, 3) 指向两行的第二列，橙色 1 标出新写入位 | `PACKETS`、`draw_packets()` |
| 完成后可跳过连续已收包 | 浅绿底标出连续前缀。Path 1 第四列的 1 前面隔着 0，保留灰底 | `draw_row()` 中的 `prefix` |
| 各路径独立推进 | 底部绿字按路径顺序列出新的 eStripe | `NEXT_BASES`、`reduction-result` 组 |

## 可迁移改造点 / Adaptation Guide

- 修改共享起始条带 `STRIPE` 与各行状态 `BITS`。首列完成后，从每行第二列起连续数 1。新基址等于起始条带号加 1，再加上这个计数。将结果写入 `NEXT_BASES`。
- 修改 `PACKETS` 中的条带号、路径号、包框位置及折线高度，箭头终点由条带偏移和行坐标算出。
- 调整窗口宽度或路径数时，同步修改 `LAYOUT` 的列数、列距、行顶和文字基线，并在 `draw()` 中重排高亮框与底部结果。若各行起始条带不同，应改用逐行基址计算列号。
- `PALETTE` 控制配色，`FONTS` 控制正文和强调文字的字体。

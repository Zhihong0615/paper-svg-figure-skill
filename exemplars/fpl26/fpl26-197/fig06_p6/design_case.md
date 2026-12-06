# 有序条带的状态递推与位图生成 · Stripe-by-stripe bitmap generation

**Paper** — *Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs*, FPL 2026, Fig. 6.

**Caption** — “Completion Manager uses retrieved drop counts from Data Manager for generating drop bitmap. 4 Stripes are completed as an example.”

**Replica** — 1087 × 537 px，ink_iou = 0.9828，MAE = 3.97。

## 适用原文场景 · When to Use

当论文需要解释“一次查询返回的计数怎样影响多个后续输出”时，可用一行表示一次完成事件。图中 Stripe 1 返回四条路径的丢包计数 (4, 1, 1, 0)。其中三个非零计数分别消耗一次后，留下 (3, 0, 0, 0)。因此 Stripe 2 即使查询未命中，仍会输出丢包位图 {1000}。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | 生成位置 |
|---|---|---|
| 条带按序完成 | 橙色星标标出起点，左侧向下箭头串起四行 | `draw_order()` |
| Data Manager 返回命中状态与计数 | 每行左端的矩形给出计数或 Miss，中间框用绿色 Hit! 或红色 Miss! 标明是否累加 | `RESPONSES`、`draw_stripe()` |
| 每条路径保存尚未处理的丢包数 | 蓝色元组显示合并前后的状态，跨行折返箭头表示各正计数减一，零保持不变 | `previous`、`counts`、`vector()` |
| 完成元数据携带 drop bitmap | 逐路径判断计数是否大于零，青色框输出结果，1 表示丢失 | `draw_stripe()` 中的 `bits` |
| 与逐路径接收位图对照 | 红框关联 Stripe 3 的 {1110} 与右表第三列；该列从 Path 0 到 Path 3 为 1、0、0、0，此处 1 表示收到 | `TRACKING`、`draw_tracking()` |

## 可迁移改造点 · Adaptation Guide

替换 `RESPONSES` 即可演示其他四步输入序列，未命中用 `None` 表示。合并、阈值判断及传至下一行的计数由 `draw_stripe()` 推导。同步更新 `TRACKING` 中的接收记录，并核对新协议的路径顺序与位值约定。

调整 `LAYOUT` 可改变画布、阶段框和输入输出框的位置。若更改示例行数或红框所在步骤，还需调整跨行箭头、右表列框与引线坐标。颜色和字体分别由 `PALETTE` 和 `FONTS` 管理，更换字体时应复核 `label()` 使用的字宽与基线校准值。

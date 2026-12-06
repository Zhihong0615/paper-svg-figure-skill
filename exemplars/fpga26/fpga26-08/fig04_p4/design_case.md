# 完成条件驱动的滑动窗口 · Predecessor address window

**论文来源**　*Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS*，FPGA 2026，图 4。

**原图图注**　“Figure 4: Predecessor Address Window. Multiple addresses of the predecessor operation are compared with the latest successor address. The window slides to the left to the next successor address only after the oldest predecessor inside it has completed.”

**复刻指标**　1490 × 322 px，ink_iou = 0.9784，mae = 1.54。

## 适用原文场景 · When to use

当论文需要解释“当前操作要与哪些历史实例比较，以及何时才能切换到下一组”时，可用并排的两个快照。本文的例子是循环中的潜在读后写依赖。一次 load 需要检查若干次 store 的地址，设计参数 N 决定能同时检查多少个前驱实例。

## 原文语义 → 视觉元素映射表

| 原文概念 | 视觉编码 | draw.py 入口 |
|---|---|---|
| 前驱和后继操作各自产生地址序列 | 上下两行圆点分别标为 pred、succ。虚线箭头连接相邻实例，较旧实例位于右侧 | draw_panel 中的 pred / succ 两行 |
| 比较范围由设计时参数 N 限定 | 灰色实线框圈住三个彩色前驱，框上标 N = 3 | window、LAYOUT 的 window_size |
| 最新后继地址要与窗口内每个地址比较 | 三条实线箭头汇聚到一个后继，黄色 =? 标签表示地址相等性检查 | comparisons 分组、arrow |
| 最旧前驱完成后，窗口才可前移 | 左图的灰弧箭和虚框预示移动；右图中蓝色实例退出，紫色实例进入，青色和红色保留 | STATES 的 active、colors、shift |
| 同步切换比较对象 | 下排高亮点也向左移一格，成为下一组比较的共同端点 | focus、LAYOUT 的 pitch |

## 可迁移改造点 · Adaptation guide

- 调整历史深度时，修改 LAYOUT 中的 window_size，同时为 STATES 中每个状态提供等长的 colors 序列。跨快照保留的实例沿用同一颜色，便于读者跟踪。
- 调整序列长度、间距和行距时，分别修改 count、pitch 和 row_gap。active 是窗口首个前驱和当前后继的列索引，从 0 开始。
- 重排版面时，用 origin、window、labels 和 time_x 定位各面板，并同步调整 window 函数中的滑动弧线及比较标签的横向间距。PALETTE 和 FONTS 控制配色与字体。

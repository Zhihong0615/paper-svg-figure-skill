# 面积–时序权衡矩阵 · Area–timing trade-off matrix

**来源 / Source**　*Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS*, FPGA ’26，图 10，Histogram 基准。

**原图注 / Caption**　“Figure 10: Detailed Timing and Area Results of Our Approach Compared to the LSQ-Based Approach for Histogram.”

**复现 / Fidelity**　2106 × 1600 px。相对于 `target.png`，ink_iou = **0.8801**，mae = **2.22**（每通道 0–255）。

## 适用原文场景 / When to use

当论文用同一组参数扫描比较两种硬件实现，并需要解释执行时间为何随面积变化时，可采用此矩阵。先读 (a) 的面积与时间权衡，再沿同一行查 (b) 的周期数与 (c) 的关键路径。对于本文的 Histogram，蓝色点从 N=3 到 N=4 时，周期数从 2036 降至 1639，关键路径却从 5.26 ns 增至 7.31 ns，因此执行时间回升。下两行检验改用 LUT 或 FF 衡量面积后，这一关系是否依然成立。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念或论点 | 视觉编码 | 对应代码 |
|---|---|---|
| LSQ 队列尺寸与自定义电路的 N 值是两套参数 | 砖红三角配成对尺寸 (2,2)…(16,16)，蓝色圆点配 N=0…8；连线按各自参数的扫描顺序绘制 | `SERIES`、`marker()`、`series()` |
| 在不同面积度量下检查 Pareto 优势 | 三行横轴依次为 Slice、LUT、FF 数量；同一行三列共享资源数值，向左表示用量更少 | `RESOURCES`、`SERIES[*]["resource"]`、`X_LIMITS` |
| 两种设计利用相似的访存重排机会 | 中列显示时钟周期数（千周期）。大尺寸端的两条曲线都趋近 1.05 千周期 | `cycles`、`METRICS` |
| 关键路径增长可能抵消周期节省 | 右列以 ns 显示关键路径；左列用周期数 × 关键路径 / 1000 得到 μs。跨列追踪相同编号即可核对 | `cp`、`series()` |

## 可迁移改造点 / Adaptation guide

1. 在 `SERIES` 中替换方法名称、各配置的资源计数、周期数与关键路径。每种方法的不同数组应按相同配置顺序排列。
2. 用 `RESOURCES`、`METRICS`、`TITLES` 更新行列与单位；用 `X_LIMITS`、`X_TICK_STEPS`、`Y_LIMITS` 设置比较范围。若采用不同的时序指标，同时更新 `series()` 的单位换算。
3. 在 `series()` 中调整配置编号；用 `LSQ_OFFSETS` 和 `OUR_OFFSETS` 为密集点留出标签空间。版面、配色和字体分别由 `LAYOUT`、`PALETTE` 和 `FONTS` 控制。

# 带线速基准的多系列吞吐量曲线 / Throughput scaling against line-rate benchmarks

**论文来源**　*Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs*，FPL 2026，图 7。

**Caption**　“Throughput scalability of COMET-style bitmap and COMET Cache implementations relative to MTU size.”

**复刻指标**　864 × 499 px · ink_iou = 0.9150 · mae = 3.05（RGB 通道取值 0–255）。

## 适用原文场景 / When to use

当实验段落需要同时回答“改变报文尺寸后吞吐量怎样增长”和“哪些配置达到了给定线速”时，可采用此图式。本文通过调整 MTU 改变数据包到达间隔。在同一个 MTU 上比较 8 路 Cache 与 8 路 Bitmap，可观察跟踪架构的差异。沿同一条曲线从左向右读，则可观察该配置对 MTU 的响应。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念或论断 | 图中应读出的证据 | 对应绘图结构 |
|---|---|---|
| MTU 从 128 B 逐次翻倍至 4 KiB | 等距横轴每前进一步表示尺寸翻倍 | `MTU` 的六个有序标签 |
| 接收端吞吐量随 MTU 变化 | 同一线性纵轴上的点高表示 Gbps，连线串起同一配置的六个测量点 | `SERIES` 中的吞吐量与 `y_at()` |
| Cache 的 4、8、16 路配置 | 绿色菱形、蓝色圆形、紫色方形各代表固定路径数 | `SERIES`、`PALETTE`、`marker()` |
| 同为 8 路时，4 KiB 处 Bitmap 接近 400 Gb/s，Cache 超过 1.6 Tb/s | 最右端红色叉号低于绿色基准线，蓝色圆点高于红色基准线 | `bitmap8`、`cache8` 与 `RATES` |
| 16 路 Cache 在 4 KiB 处约达 1.2 Tb/s | 最右侧紫色方形邻近标有 1.2 Tbps 的蓝色水平虚线 | `cache16` 与 `rate1200` |

## 可迁移改造点 / Adaptation guide

- 将自变量标签写入 `MTU`，按相同顺序把各配置的实测值写入 `SERIES`。本复刻中的数值由原图点位估算。若新实验需要表达数值间距，应同步调整 `xs` 的映射。
- 在 `RATES` 中设置基准值、标签、颜色键与文字偏移量。参考线与实测值共用纵轴单位，以便直接比较。
- 用 `LAYOUT` 调整画布、纵轴上限、绘图区与图例，用 `FONTS` 和 `PALETTE` 调整字级与配色。变更指标时，同步修改 `draw()` 中的轴标题、单位与刻度。

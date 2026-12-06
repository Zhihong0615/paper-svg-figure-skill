# 分组相联存储查找图 · Set-associative lookup

**来源**　*Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs*，FPL 2026，Fig. 5，p. 6。

**原图图注**

> Fig. 5: Set-associative memory structure in Data Manager tracks lost packets across all paths. By restricting its state updates to the eStripe vector and emitting loss and completion requests asynchronously, the Preprocessor enables concurrent packet processing and completion handling, avoiding pipeline hazards and sustaining high throughput.

**复刻验证**　1000 × 515 px，ink_iou = **0.9816**，mae = **4.45**（RGB 通道值范围 0–255）。

## 适用原文场景 · When to use

当原文需要说明“多个键映射到同一组时，怎样找到其中一个键并取回它的整条记录”时，可用此图式。本文的键是 stripe number。高抖动下，多个在途 stripe 可能落入同一组；组内多路为它们保留独立条目。更新和完成处理复用同一查找路径，前者修改指定路径的计数，后者读出计数并释放条目。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | 对应绘图结构 |
|---|---|---|
| Stripe number 的低位选组，高位区分组内条目 | 顶部地址框拆成 Tag 和 Set Index；括号标出索引位数，两条导线分别通向比较器和存储阵列 | `fields()`、`connections()` |
| 每组有 N 路，每个条目有有效位 | 左阵列每列代表一路，Tag 与窄格 V 成对出现；纵向省略号代表重复的组 | `tag-memory`、`memory()` |
| 同一条目的元数据和计数对应同一组、同一路 | 两个阵列并排，Tag 0 / 1 / N 分别对应 Blk 0 / 1 / N；右括号标出 M Sets | `data-memory`、`set-count` |
| 一个 stripe 保存各路径的丢包计数 | 蓝色字段条用两条虚线连接到一个 Blk 的两端，展开块内的四个计数器 | `per-path-counters`、`LAYOUT["paths"]` |
| 匹配有效标签后读出对应路的数据 | Comparators 的输出线标记为 N，与各路数据一起进入 N to 1 Mux，结果从右侧输出 | `connections()`、`comparison-and-way-selection` |

## 可迁移改造点 · Adaptation guide

- **改变记录内容**　修改 `LAYOUT["paths"]` 和 `fields()` 中的字段名称。该函数按路径数均分顶部计数条；可通过 `label()` 的宽度参数适配长名称。
- **改变存储组织**　`LAYOUT["ways"]` 给出三列示例的路标，`tag_columns` 和 `data_columns` 控制列位置。增减显式行列时，同步调整 `memory()` 的单元格、有效位分隔线和省略号，以及 `connections()` 的接线端点。
- **改变读出逻辑或版式**　通过 `LAYOUT["compare"]`、`LAYOUT["mux"]` 调整逻辑块，用 `route()` 重接导线。颜色和字体集中在 `PALETTE`、`FONTS`；原图标签的字宽和字距分别由 `WORD_METRICS`、`OPTICAL_SPACING` 控制。

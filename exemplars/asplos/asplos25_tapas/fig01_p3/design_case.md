# 机房气流与进风温度平面图 · Datacenter airflow and inlet-temperature map

**论文来源**　*TAPAS: Thermal- and Power-Aware Scheduling for LLM Inference in Cloud Platforms*，ASPLOS 2025，图 1，第 3 页。

> Figure 1. Sample datacenter layout illustrating 80 racks organized into 8 rows with 4 cold aisles. The rack color represents the inlet temperatures for the top server.

**复现指标**　1040 × 707 px，ink_iou = 0.9943，mae = 2.53。

## 适用原文场景（When to Use）

当段落先解释冷空气如何到达服务器，再讨论哪些位置进风较暖时，可以把气流路径和逐机架测量值放在同一张平面图上。读者从左侧 AHU 沿箭头读出供风方向，再比较同一排两端及相邻排的机架颜色。TAPAS 用这个视角说明，气流和建筑布局的差异会形成局部热点，同排机架的温差可达约 2 °C。

## 原文语义 → 视觉元素映射表（Text-to-Visual Mapping）

| 原文概念 | 图中的读法 | Python 编码 |
|---|---|---|
| 80 个机架、8 排、4 条冷通道 | 每条蓝色通道两侧各有一排，每排有 10 个带双箭头的机架 | `ROWS`、`BANK_A`、`BANK_B` 和 `draw_row()` |
| AHU 向冷通道供风 | 左侧黑底 AHU 标签定位供风端，蓝色虚线箭头向右延伸 | `supply()`、`LAYOUT["supply_x"]` |
| 服务器从前侧吸风，向热通道排风 | 上排的小箭头向上，下排向下，均从蓝色通道指向桃色区域 | `draw_row()` 按排的位置翻转箭头 |
| 顶层服务器的进风温度中位数随位置变化 | 机架填色与右侧 18–23 °C 色标对应，最下排靠右的深红机架突出局部高温 | `ROWS` 的逐机架颜色编码、`CLASSES`、`legend()` |

## 可迁移改造点（Adaptation Guide）

- **更换平面布局**　成对修改 `ROWS` 的上下边界与机架位置。用 `BANK_A`、`BANK_B` 设定重复排布，用 `staggered()` 调整错位的机架。同步移动 `build()` 中的通道标签和引线端点。
- **更换测量数据**　当前颜色编码来自原图采样。用于新数据时，按实际位置排列测量值，让机架填色与 `legend()` 共用新温标，并更新单位和测量对象。
- **更换供风方向**　修改 `supply()` 的箭头方向和 AHU 位置，再按服务器朝向调整 `draw_row()` 的上下翻转，使每个小箭头都从进风侧指向排风侧。

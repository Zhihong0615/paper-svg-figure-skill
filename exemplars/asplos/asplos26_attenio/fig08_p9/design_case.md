# PE 阵列总览与 MAC 放大图 / PE array with MAC detail

**论文来源**　*I/O Analysis is All You Need: An I/O Analysis for Long-Sequence Attention*，ASPLOS 2026，第 9 页。  
**原图图注**　“Figure 8. Organization of the PE array.”  
**复现指标**　890 × 286 px，ink_iou = 0.9708，mae = 2.81。

## 适用原文场景 / When to Use

当段落描述阵列规模，同时需要说明一个重复单元如何执行运算时，可用左图交代层级与数量，用右图展开单元内部的数据通路。本例中，原文通过两个维度描述 PE 阵列，共 p 条 MAC line，每条包含 q 个 MAC。缓存、缓冲区及运算符之间的具体连接取自图中细节。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 读图方式 | draw.py 中的编码 |
|---|---|---|
| p 条 MAC line | 从前向后读 1、2、p；错位叠放的灰色板表示不同的行，斜向省略号表示中间行 | `LAYOUT["layers"]`、`plate()`、`dots()` |
| 每条含 q 个 MAC，总计 pq 个 | 沿前排横读 MAC₁、MAC₂、…、末端带下标 q 的 MAC；重复方框给出行内维度 | `cell_offsets`、`cell_size`、下标 `tspan` |
| 阵列参与计算 QᵢKᵀ | 从前排末端 MAC 的两条虚线进入右图，沿箭头读取乘法与后续累加 | `detail-leaders`、`multiplier`、`adder` |
| 图中所示的片上数据通路 | 黄色长框表示 On-Chip Cache；KV Buffer 的蓝色输出与缓存的橙色输出在乘法器汇合，绿色返回路径连接加法器与缓存 | `draw_detail()` 中的缓存框、缓冲框与 `mac-dataflow` 箭头组 |

## 可迁移改造点 / Adaptation Guide

- **替换阵列组织**　调整 `LAYOUT["layers"]` 的位置与行索引，以及 `cell_offsets`、`cell_size`。修改索引时同步更新 `plate()` 中的末端标签和旋转标签位置。
- **替换计算单元**　在 `draw_detail()` 中更改操作符和有向连线，通过 `frame`、`cache`、`buffer` 调整框体尺寸。将 `main()` 中的两条放大引线对准选中单元。
- **保持总览与详图的颜色对应**　通过 `PALETTE` 统一修改线色。新架构的端口位置改变时，同时调整 `draw_array()` 中的分支及详图中的对应箭头端点。

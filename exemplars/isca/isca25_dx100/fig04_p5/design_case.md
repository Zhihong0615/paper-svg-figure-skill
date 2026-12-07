# 分片表结构与反向索引链 / Banked tables with backward links

**Paper** — *DX100: A Programmable Data Access Accelerator for Indirection*, ISCA 2025, Fig. 4.

**Caption** — “Figure 4: (a) Row Table, (b) Row Table Slice, and (c) Word Table architecture of Indirect Access unit.”

**复刻结果 / Fidelity** — 926 × 835 px，ink_iou = 0.9919，mae = 3.94（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当论文需要解释间接访存请求如何按 DRAM 行重排、按列合并，同时保留每个目标字的迭代编号时，可采用此图式。读者先看 (a) 确定每个 bank 的存储容量，再沿虚线展开 (b) 的字段，最后用一个 Tail i 值在 (c) 中追踪同列请求。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文语义 | 视觉编码与源码 |
|---|---|
| 每个 DRAM bank 对应一个 slice，每片跟踪 64 行、每行最多 8 列 | (a) 的叠层矩形与三个方向的尺寸箭头分别编码分片数、行数和列数。见 `overview()`。 |
| BCAM 关联查找行地址，并记录有效与发送状态 | (b) 左侧 Row Info 将 V、S、RO 排在同一行。右侧 SRAM 表的同一水平位置对应同一条行记录。见 `ROW_DATA`、`COLUMNS`。 |
| SRAM 为每行保存多列的有效位、发送位、缓存命中位、列地址和链尾 | Column 0 与 Column 7 共用 V、S、H、CO、Tail i 表头，中间省略号表示重复列组。见 `COLUMN_HEADER`、`slice_detail()`。 |
| Tail i 将列记录关联到 Word Table 中的迭代号 | 两表复用行色。例如列地址 0×42 的红色记录给出 Tail i = 7，对应 (c) 的红色第 7 号条目。见 `TAIL_COLORS`。 |
| Prev. i 指向上一次访问同列的迭代，WO 给出字在列内的偏移 | 从条目 7 沿表外红色箭头读到 4，再到 2。条目 2 的横线表示链结束。见 `WORDS`、`word_table()`。 |

## 可迁移改造点 / Adaptation Guide

- **换数据与关系**。在 `ROW_DATA` 和 `COLUMNS` 中替换地址及状态位，在 `WORDS` 中逐项填写字偏移与前驱编号。同步调整 `TAIL_COLORS` 和 `word_table()` 中的 `routes`，使链尾颜色和箭头与新数据一致。
- **换容量与字段**。在 `overview()` 中更新分片乘积、行数和列数。在 `COLUMN_HEADER` 与数据行中增删字段后，调整 `LAYOUT` 内对应网格的边界数组。增加可见行时，同步扩展文字基线数组。
- **换版式与样式**。`LAYOUT` 控制面板边界、叠层位置与网格尺寸。`PALETTE` 和 `FONTS` 管理配色与字体。移动面板时，在对应绘图函数中同步平移标题、标注和放大引线。

# 按 token 分配的存储矩阵与通道时序对照 / Memory mapping and AXI schedules

**论文来源**　*SkipOPU: An FPGA-based Overlay Processor for Large Language Models with Dynamically Allocated Computation*，FPL 2026，图 6。

**原图注**　“Fig. 6. (a) Token-wise memory mapping scheme for KV cache (b) Channel interference to load KV cache from previous layer.”

**复刻结果**　1822 × 674 px，ink_iou = 0.9581，mae = 2.63。

## 适用原文场景 / When to Use

当一段论述同时涉及“数据存在哪个端口”和“并行读取时哪些通道会等待”，可将分配矩阵与时序图并排。本例左图说明未跳过的 token 如何按层分配 KV cache；右图让读者沿同一条 AXI 通道对比有争用与无争用时的传输间隙。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| Token-wise KV cache mapping | 同一列内重复 token 上标，纵向列出其连续切片 [0 : C]、[C : 2C]；列头标明 HBM 端口 | `PORTS`、`cache_entry()` |
| 相邻解码层 i 与 i+1 | 两个大括号划分行组，下标标明层号；各列分别列出该层示例 token | `brace()`、`allocation()` |
| 从前层加载 KV cache 时发生通道争用 | AXI.0、AXI.1 隔槽传输；虚线与双向箭头标出一次空档的时长 | `SCHEDULES[0]`、`contention-annotation` |
| 无通道干扰的对照情形 | 保留通道的纵向位置和时隙宽度，四行各连续排列五个传输块 | `SCHEDULES[1]`、`scheduling()` |

## 可迁移改造点 / Adaptation Guide

- 更换分配策略时，编辑 `PORTS` 中的列索引、端口号、两层 token 编号与颜色。用 `LAYOUT["columns"]` 调整列边界，在 `cache_entry()` 中替换切片表达式。
- 更换访问模式时，在 `SCHEDULES` 中逐通道列出占用的时隙。两种情形共用 `slot_pitch` 和 `burst_width`，使相同长度的空档表示相同的等待时间。
- 通道数或等待位置改变时，在 `scheduling()` 中同步移动通道标签、争用虚线及箭头。配色与字体分别集中在 `PALETTE` 和 `FONTS`。

# 双面板 KV 缓存调度对照图 · Paired KV-cache schedules

**来源**　*SkipOPU: An FPGA-based Overlay Processor for Large Language Models with Dynamically Allocated Computation*，FPL 2026，第 4.4.3 节，图 7。

**原图注**　“Fig. 7. (a) Valid KV cache scheduling. (b) Invalid KV cache scheduling.”

**复刻指标**　1822 × 659 px，ink_iou = 0.9402，mae = 3.81。

## 适用原文场景 · When to use

当段落要解释一组 KV 缓存访问如何受层间状态、通道冲突和读写端口数量影响时，可用此图。读者先沿同一列比较两层状态，再沿底行追踪条目进入哪一轮。本文以连续层与非连续层注意力为两个案例，分别展示有效调度与无效调度。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中如何阅读 | 绘图入口 |
| --- | --- | --- |
| 相邻层的 KV 条目状态 | 两行分别标为 BMᵢ 与 BMᵢ₊₁。同列复用十六进制标识，橙色与灰色显示位图状态。 | `ADDRESSES`、`GRAY_CELLS`、`tile()` |
| 通道归属与冲突 | 第一行上方的 0–3 是对应列的通道号。右图弧形双箭头连接竞争同一通道的访问位置。 | `PANELS[*]["channels"]`、`contention()` |
| 逐轮调度 | 左图 HBM + BUF 调度把重排后的序列分为三轮。右图 HBM 调度保持原顺序，分为 R1–R6。横箭头表示各轮跨度。 | `PANELS[*]["rounds"]`、`span_arrow()` |
| 缓冲区和 HBM 的端口约束 | 底部花括号对应一段连续访问，文字标出 BUF 读端口、BUF 写端口或 HBM 端口。 | `brace()`、`panel()` 中的 `notes` |
| 需要逐项核对的访问 | 红色虚线框圈出选定条目或相邻的小组，可与上方同标识条目对照。 | `PANELS[*]["highlights"]` |

## 可迁移改造点 · Adaptation guide

1. 替换工作负载时，修改 `ADDRESSES`、两层的 `GRAY_CELLS` 和各面板的通道串。若新增标识，在 `GLYPHS` 补入字形定位参数。
2. 每个 `rounds` 字符串代表一轮，字符顺序就是执行顺序。同步更新各轮的 `label_offsets`，以及按底行位置计数的 `highlights`（起始索引从 0 开始，第二项为框选数量）。
3. 更新资源约束时，调整 `notes` 的括号端点与端口标题，并将 `contention()` 的端点对准相应通道列。
4. 使用 `LAYOUT` 调整画布、行坐标、列距及轮间距，使用 `PALETTE` 和 `FONTS` 调整配色和字体。改变图幅后，同时校准页眉、面板标签及资源注释的位置。

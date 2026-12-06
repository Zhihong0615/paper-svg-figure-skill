# 异构 FPGA 资源列布局图 · Heterogeneous FPGA column floorplan

**论文来源 / Source**　*NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference*, fpl26，图 1。

**图注 / Caption**　“Fig. 1: Overview of the proposed IMC-enhanced heterogeneous FPGA architecture. IMC hard blocks are embedded as dedicated columns alongside CLBs, DSPs, and BRAMs.”

**复刻指标 / Fidelity**　1001 × 436 px，ink_iou = 0.9948，mae = 1.05。

## 适用原文场景 / When to Use

当段落的核心论点是“新增硬块以专用列的形式嵌入既有 FPGA 阵列”时，用共用边框表达集成，用列的位置表达相邻关系。读者可以从图例辨认原有资源，再沿阵列找到两处 IMC。列宽在此用于突出架构角色。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python / SVG 对应项 |
|---|---|---|
| FPGA fabric 集成异构资源 | 一个浅灰底、深灰边框包住全部资源列 | `LAYOUT["frame"]`，`fpga-fabric` |
| Dedicated IMC columns | 第 6、10 列使用浅蓝宽矩形，各在中央标注 IMC | `COLUMNS` 的两个 IMC 条目，`label()` |
| Alongside CLBs, DSPs, and BRAMs | 蓝色 CLB、绿色 DSP、橙色 BRAM 窄列穿插排列，与顶部图例逐色对应 | `PALETTE`，`COLUMNS`，`resource-legend` |
| I/O（图例） | 上下边缘各排八个双框端口，图例复用同一符号 | `io_symbol()`，`io-top`，`io-bottom` |

## 可迁移改造点 / Adaptation Guide

- **更换阵列组成**　按从左到右的顺序修改 `COLUMNS`。每项指定资源类型、左右边界及上下边界的描边中心线坐标。
- **更换资源类别**　在 `PALETTE` 中定义填色，并同步调整 `draw()` 中的图例类别与 `LAYOUT["key_centers"]`。通过列循环中的标签条件选择要重点标出的硬块。
- **调整阵列尺寸与端口**　用 `LAYOUT` 的 `canvas`、`frame` 定义画布及阵列边界，用 `pad_centers`、`pad_rows`、`pad_size` 定位端口。字体与字号由 `FONTS` 控制。

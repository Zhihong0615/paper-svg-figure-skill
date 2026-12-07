# 可配置 CAM 块的更新与搜索通路 / Configurable CAM block

**来源 / Source**　*Configurable DSP-Based CAM Architecture for Data-Intensive Applications on FPGAs*，DAC 2025，第 3 页，图 3。原图图注为 “Fig. 3: Architecture of DSP-based CAM block.”

**复刻指标 / Fidelity**　1048 × 386 px，ink_iou = 0.9492，mae = 2.20。

## 适用原文场景 / When to Use

当段落从单个计算或存储单元转向整个可配置模块，并解释多种操作如何共享一组单元时，可采用此图式。本文的 DSP-based CAM cell 提供存储和比较逻辑。要解释块级更新与搜索，还需交代地址如何映射、搜索数据如何广播，以及各单元的结果如何汇入编码器。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文或图中的概念 | 视觉编码 | draw.py 中的位置 |
|---|---|---|
| DeMUX 分派输入 | 左侧两条带斜杠的输入支路标出控制信号和数据位，梯形向右连接后级逻辑 | `input-demultiplexer`、`wedge()` |
| Update logic | 地址控制器向下连接 Mapping；蓝色总线分支通向各行，与 register A:B 标注同色 | `update-search-logic`、`mapping-fanout` |
| Search logic | Broadcast 框经橙色总线向每行分发搜索数据，与 register C 标注同色 | `broadcast-fanout`、`register-annotations` |
| 可配置数量的 CAM cells | 等宽矩形纵向排列，末行前的竖向省略号表示可继续扩展 | `cam-array`、`LAYOUT["rows"]` |
| Reset | 黑色路径直接从 DeMUX 引出，经独立竖线接入每行 | `reset-fanout` |
| Output Encoder | 每行的深蓝色结果箭头进入同一梯形编码器，右侧输出一条箭头 | `output-encoder`、`arrow()` |

## 可迁移改造点 / Adaptation Guide

- **调整阵列规模**　修改 `LAYOUT["rows"]` 的各行顶边位置，同步调整 `LAYOUT["buses"]` 的分支高度、结果箭头的 `mid` 坐标和省略号位置。按行数复用 `box()` 绘制单元。
- **替换操作通路**　按新设计改写控制框文字、寄存器标注及其引线。通过 `PALETTE` 统一修改各通路的线色和文字色，并调整对应的浅色框底。
- **调整输入输出边界**　编辑 `LAYOUT["demux"]` 和 `LAYOUT["encoder"]` 的顶点，同时移动端口箭头与旋转标签。用 `FONTS` 统一设置字族。

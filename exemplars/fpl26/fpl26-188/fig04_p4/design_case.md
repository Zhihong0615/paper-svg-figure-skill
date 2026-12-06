# 从脉冲位图到计算阵列 · Event-driven convolution dataflow

**原型 / Archetype**　上半部用网格和存储字解释一个地址装什么，下半部沿硬件路径展示如何把一个置位转换成送往计算阵列的事件地址。

**来源 / Source**　Yuehai Chen and Farhad Merchant, *ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression*, FPL 2026, Fig. 4.

**图注 / Caption**　“Fig. 4: Hardware implementation of event-driven convolution.”

**复刻验证 / Fidelity**　1058 × 650 px，ink_iou = **0.9712**，mae = **3.39**（8-bit RGB）。

## 适用原文场景 / When to Use

适用于论文需要同时解释数据布局和处理速率的段落。本文先定义同一空间位置的跨通道脉冲如何组成一个 SRAM 字，再说明过滤器如何提取最低有效置位并查表，每周期识别一个有效事件位置。读者可用表中的实例验证位序，例如 `00...0100` 对应地址 2。

## 原文语义 → 视觉元素映射 / Text-to-Visual Mapping

| 原文概念 | 图中如何表达 | Python / SVG 定位 |
|---|---|---|
| 同一空间位置的跨通道脉冲按地址存储 | 输入网格的色块与 Spike SRAM 示例行同色，红色虚线连接空间位置与存储字 | `channels()`、`SPIKE_ROWS`、`channel-to-memory` |
| 提取最低有效置位的 one-hot 编码 | ② 的寄存器、逻辑门和反馈线展示位运算 | `event_filter()` |
| 每周期识别一个有效位置 | 两列表把单一置位译为整数地址；箭头从过滤器指向 ③ AER FIFO | `LOOKUP`、`one-hot-position-table`、`aer-fifo` |
| 权重与事件送入计算核心（图示） | Weight SRAM 的索引矩阵向下供数，事件队列从侧面接入 EPE 簇 | `memories()`、`epe-core` |
| 簇内的计算与缓冲（图示） | ④ 的斜线剖面露出重复 WPE，向下的箭头连接 ⑤ Elastic FIFO | `compute_pipeline()`、`wpe-block` |

## 可迁移改造点 / Adaptation Guide

- **存储格式**　改 `SPIKE_ROWS` 的位串与 `CHANNELS` 的颜色顺序，并同步调整 `memories()` 中的列边界、位标签位置和权重索引。
- **事件编码**　改 `LOOKUP` 中的编码和地址对。若查表行数改变，同步更新 `event_filter()` 的行位置、基线与面板高度。
- **计算组织**　改 `compute_pipeline()` 中的队列行、WPE 排列与阵列尺寸标签。移动模块时同步更新 `wire()` 的端点，使数据流仍落在对应接口。
- **版面与风格**　`LAYOUT` 定义画布和主要外框，`PALETTE` 与 `FONTS` 控制配色和字体。各模块使用独立 SVG 组，整组移动时可保留内部对齐。

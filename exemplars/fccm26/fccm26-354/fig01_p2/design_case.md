# 异构瓦片阵列与双互连 · Heterogeneous tile array with two interconnects

**论文来源 / Source**　*The Optimal, The Fast, and The Hybrid: Automatic Placement and Routing for AIE Arrays*，FCCM 2026，图 1。

**原图图注 / Caption**　“Fig. 1. AIE array architecture in the XDNA2 NPU devices.”

**复现指标 / Fidelity**　976 × 1012 px，ink_iou = 0.9845，mae = 2.61（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当论文需要同时说明阵列的空间排列、各类瓦片的内部资源，以及瓦片之间可用的通信路径时，可采用此图式。本文描述的 XDNA2 阵列规模为 6 × 8；原图选取三列示意，以重复结构和边缘箭头表达阵列的延伸。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 读者可见的编码 | Python 实现 |
|---|---|---|
| 二维异构阵列 | 各列结构相同；从上至下依次为两行计算瓦片、一行存储瓦片和一行接口瓦片 | `LAYOUT["tile_left"]`、`LAYOUT["rows"]` |
| 计算瓦片含 VLIW 核与本地存储 | 浅蓝框内左侧是 Core，右侧上下排列 Mem、DMA | `draw_tile()` 的 compute 分支 |
| 存储瓦片提供 512 KB 暂存空间，容量为计算瓦片本地存储的 8 倍 | 绿色瓦片仅含 DMA、Mem；容量差异由正文说明，框面积不编码字节数 | `draw_tile()` 的 memory 分支 |
| 互连支持不同类型的访问 | 黑色双箭头形成经过方形节点的 AXI-Stream 网格；蓝色双箭头直接连接可共享访问的瓦片。底部图例解释两者 | `draw_network()`、`link()`、`interconnect-legend` 组 |
| Shim 瓦片提供外部存储接口 | 紫色瓦片内的 DMA 与下方横跨各列的 DRAM 色带通过黑色双箭头关联 | `draw_tile()` 的 shim 分支、`external-memory` 组 |

## 可迁移改造点 / Adaptation Guide

- **阵列规模**　修改 `LAYOUT["tile_left"]` 中的列坐标及 `LAYOUT["rows"]` 中的类型、顶边和高度，同步调整画布、左右边界及 DRAM 位置。`stream_offsets` 保留原图各段的细微偏移，新布局可设为空字典。
- **瓦片资源**　在 `draw_tile()` 中用 `component()` 增减内部模块。新增瓦片类别时，同时指定其底色、标题位置与互连规则。
- **通信语义**　在 `draw_network()` 中指定连接端点和适用行，保持图例文字与 `PALETTE` 中的连线颜色一致。通过 `FONTS` 统一调整文本层级。

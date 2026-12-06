# 列容量阈值与延迟转折 / Column capacity and latency

**原型**　固定计算量的参数扫描图，配以逐配置的硬件放置图。  
**来源**　*Design Rules for Extreme-Edge Scientific Computing on AI Engines*, FPL 2026, Fig. 6, p. 7.

**Original caption**

> Fig. 6. Latency impact of exhausting the available AIE columns. We use a dense model with 8 layers, each of size (8,192,192), datatype i8×i8, and API tile size (4, 8, 8) each implemented in PK×PN=12 compute tiles so other latency factors remain unchanged. We then vary the spatial tiling asymmetry (PK, PN). The results show that column-wise expansion improves performance only up to the single-band column limit; once layers spill into multiple bands, resource contention introduces a latency penalty.

**复刻检验**　1078 × 1039 px，ink_iou = 0.9850，mae = 4.10。折线数值根据原图点位估读。

## 适用原文场景 / When to Use

当论文段落同时提出“调节资源分配比例可缩短延迟”和“超过物理容量后收益反转”时，可用此图式串联观测结果与放置机制。本例从 (2,6) 改为 (3,4) 后，八层模型的延迟下降。继续扩展至 (4,3) 时，列需求首次超过 31，部分层移入第二个放置带，八层延迟开始回升，而单层延迟变化很小。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应源码 |
| --- | --- | --- |
| 每层固定占用 12 个计算瓦片 | 四根灰色条均止于 12，深蓝和浅蓝条分别显示两个方向的并行度 | `bar_plot`, `TILINGS` |
| 比较八层端到端延迟与单层延迟 | 在同一微秒刻度上，用红色实线和浅红虚线连接四个配置的观测点 | `latency_plot`, `LATENCY` |
| 当前实现可使用 31 列 | 网格每格代表一个瓦片，跨全宽的紫色双箭头标明列上限 | `LAYOUT['columns']`, `placement`, `arrow` |
| 每个层块须整体放置 | 桃色区域按层块分隔。(4,3) 共需 32 列，分为 28 + 4；(6,2) 共需 48 列，分为 30 + 18 | `placement` 中的 `band` 与 `callout` |
| 从单带切换为双带 | 两张统计图的点线均划在第二与第三个配置之间，浅灰底色标识双带配置 | `latency_plot`, `bar_plot` |

## 可迁移改造点 / Adaptation Guide

1. 用新实验的配置替换 `TILINGS`，按相同顺序填写 `LATENCY` 的两组观测值，并据单位和数值范围调整纵轴。
2. 在 `LAYOUT` 中修改层数、可用列数及单元宽度。放置图按每带可容纳的完整层块数分配空间。若改变配置数量或需要三个以上的带，须同步调整面板高度、网格行坐标、分带逻辑及两张统计图的阈值底色。
3. 在 `placement` 中更新列数箭头、配置标签及文字框。新文字可直接使用 `callout` 的整行宽度参数，已有标注的逐词间距由 `WORD_LAYOUT` 控制。
4. 通过 `PALETTE` 和 `FONTS` 更换配色与字族，保留两张统计图与右侧示意图一致的配置顺序。

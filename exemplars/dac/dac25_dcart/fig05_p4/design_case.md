# 双流水线与片上缓冲区 · Dual-pipeline microarchitecture

**来源 / Source**　*A Data-Centric Hardware Accelerator for Efficient Adaptive Radix Tree*，DAC 2025，图 5。

**原图图注 / Caption**　“Fig. 5. Microarchitecture of DCART, where blue solid lines and green solid lines denote data flow and on-chip memory transfers, respectively”

**复刻指标 / Fidelity**　794 × 383 px，`ink_iou` 0.9875，`mae` 3.28。

## 适用原文场景 / When to Use

当论文既要说明操作经过哪些流水级，又要交代各级读写哪种缓冲区时，可把缓冲区排在两条流水线之间。DCART 的 PCU 先按键前缀分桶，Dispatcher 将桶分配给 SOU。两条流水线按相反方向阅读，使前端分桶到后端执行的交接集中在右侧。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文语义 | 视觉编码 | draw.py 中的位置 |
|---|---|---|
| PCU 顺序扫描键、提取前缀，将同前缀操作归入对应桶 | 上方紫色虚线框包围三阶段，蓝箭头从左向右 | `nodes`、`frames`、`data_links` |
| 分桶结果经调度器分配给 SOU | 绿色折线从 Combine 进入 Bucket_buffer，再经右侧青色 Dispatcher 到达 Index Shortcut | `memory_links` 中的 `write-bucket`、`dispatch-bucket`、`assign-operation` |
| SOU 查询捷径、访问树节点、触发操作并按需生成捷径 | 下方粉色虚线框含四阶段，从右向左阅读。树缓冲区和捷径缓冲区的读写分别连接对应阶段 | `nodes`、`data_links`、`memory_links` |
| 流水级间的数据流与片上存储传输具有不同含义 | 蓝色短箭头连接相邻流水级，绿色正交箭头标出传输方向，中央浅灰矩形表示缓冲区 | `PALETTE`、`arrow()`、`node()` |

## 可迁移改造点 / Adaptation Guide

- 在 `LAYOUT["nodes"]` 中修改阶段与缓冲区的名称、角色、位置及尺寸。标签以字符串元组分行，基线控制首行高度。
- 根据新架构重排 `data_links` 和 `memory_links`。每条连线按传输顺序给出端点和拐点，最后一段决定箭头方向。
- 阶段增减后，在 `frames`、`titles` 和 `canvas` 中调整分组边界、组名和画布。颜色与字号分别由 `PALETTE` 和 `FONTS` 控制。

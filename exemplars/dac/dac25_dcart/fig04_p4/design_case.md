# 并行执行单元与分层存储 · Parallel accelerator architecture

**出处 / Source**　*A Data-Centric Hardware Accelerator for Efficient Adaptive Radix Tree*，DAC 2025，第 4 页。原图注为 “Fig. 4. Architecture of DCART”。

**复刻验证 / Fidelity**　875 × 354 px，ink_iou = 0.9809，mae = 3.54（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当段落同时回答“工作怎样分组、由谁并行执行、各类数据存放在哪里”时，可采用这一布局。DCART 先按键前缀归桶，再把针对同一 ART 节点的操作交给同一 SOU，以减少同步开销。横向排列呈现单元分工，纵向分层则交代控制单元和片内外存储的位置。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文语义 | 图中编码 | 对应 SVG 组 |
|---|---|---|
| PCU 根据键前缀合并访问同一节点的操作 | 紫色圆角框，两行单元名称 | `prefix-combining-unit` |
| Dispatcher 将桶分发给多个 SOU | 青色调度框向右引出多支箭头 | `dispatcher`、`dispatch-connections` |
| 每个 SOU 处理分配的桶并维护 shortcut，避免重复遍历 | 粉色同形框错位堆叠，省略点表示可有更多实例 | `shortcut-operating-units` |
| 控制单元关联计算模块与片上存储 | 通栏灰框横跨计算层，下接存储区，双向箭头表示连接 | `control-unit`、`memory-connections` |
| 四类数据分开缓存：到达的操作、桶表、捷径表、ART 节点 | 同一虚线边界内依次放置 Scan_buffer、Bucket_buffer、Shortcut_buffer、Tree_buffer | `on-chip-memory` |
| 片内缓存减少对片外存储的访问 | Off-chip Memory 位于芯片实线边界之外，以双向箭头连接片内存储 | `chip-boundary`、`off-chip-memory` |

## 可迁移改造点 / Adaptation Guide

- 替换执行模块时，修改 `LAYOUT` 中的 `prefix`、`dispatch`、`workers` 和 `worker_size`。同步调整 `draw()` 中的名称、文本基线、分发箭头高度及控制连线端点。
- 调整存储组织时，编辑 `LAYOUT["buffers"]` 的名称与左右边界。循环会按区间绘制并居中排字。`memory`、`frame` 与 `off_chip` 分别控制片上缓存组、芯片边界与片外存储条。
- 通过 `PALETTE`、`FONTS` 和 `STROKE` 统一配色、字号与描边。保留同色堆叠来表示并行实例，不同功能单元可分配不同填色。

# 事件驱动多核架构图 · Event-driven multicore architecture

**论文 / Source**　*ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression*，FPL 2026，Fig. 3。  
**原图题注 / Caption**　“Fig. 3: The overall architecture of ExSpike.”  
**复刻指标 / Fidelity**　1068 × 1053 px，ink IoU **0.9540**，MAE **4.32**。

## 适用原文场景 · When to use

当段落同时说明“数据存在哪里、哪个事件触发计算、由哪个核执行”时，可用这类图把触发条件放在对应的数据路径上。例如，第 3 页以 AER FIFO 非空解释 EPE 启动，第 5 页以池化层后接 FC 层说明 EAFC 的使用条件。读者可以沿蓝色事件流找到两个下游核，再分别查看其内部结构。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | Python 入口 |
|---|---|---|
| ExSpike 由四个计算核组成 | 四块有名称的浅色圆角区域界定各核的职责，片上 SRAM 位于顶部 | `LAYOUT`、`PALETTE` |
| 当前层可读取普通脉冲或残差连接保存的特征图 | Spike Buffer 框内并列两块 SRAM，两条蓝线汇入 Sparse Core 的选择器 | `MEMORIES`、`storage_and_sparse()` |
| Fast Event Filter 提取有效事件地址，AER FIFO 非空触发 EPE | 筛选器与 FIFO 顺序相连，蓝色箭头从 FIFO 指向 EPE 上边界 | `storage_and_sparse()`、`connections()` |
| EPE 内有重复计算资源 | 叠放的 Cluster 0、…、31 表示重复实例，前景展开 WPE、Elastic FIFO、MPE 与 FPE | `epe_core()` |
| Attention Core 处理脉冲输入 | Q、K、V 三组位格分别接入逻辑门及求和节点 | `spike_word()`、`attention()` |
| 有效事件驱动 FC 访存与计算 | FC Controller 分别连向 FC Weight Memory 和计算区，Event 0–2 沿水平箭头排列 | `eafc()` |
| 配置、事件转发、权重及膜电位具有不同传输语义 | 红、蓝、绿三类有向连线与底部图例逐一对应 | `connections()`、`FLOW_LEGEND` |

## 可迁移改造点 · Adaptation guide

- **存储层次**　在 `MEMORIES` 中替换名称、容量及矩形尺寸。在 `connections()` 中将对应端点移到新的存储块边界。
- **计算单元**　用 `LAYOUT` 调整核边界，再在对应绘图函数中移动子模块。需要强调并行规模时，调整 `epe_core()` 的叠层标签。需要强调事件时序时，调整 `eafc()` 的事件列。
- **数据流**　在 `PALETTE` 中设置流类别颜色，在 `connections()` 中给出折点和终点，并同步更新 `FLOW_LEGEND`。

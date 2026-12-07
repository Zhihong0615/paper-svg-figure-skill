# 芯粒阵列与 KV 块访问对照 · Chiplet array and KV block access

**论文**　*L²C²: Enhancing Large-scale Chiplets for Agent Long-Context LLM Inference with Sparse and Distributed Attention*，ICCAD 2026，第 3 页。

**原图注**　“Figure 5: MCM architecture and parallel strategies.”

**复刻验证**　1025 × 480 px，ink_iou = 0.9481，mae = 4.43。

## 适用原文场景 · When to use

当论文需要解释“同一次稀疏选择，为什么在两种并行策略下产生不同的内存访问”时，可以并列展示硬件位置、单个 die 的数据归属，以及各 rank 实际读取的范围。读者能沿同一种块颜色，从 H-TP 的跨 rank 小片段追踪到 CP 的单 rank 整块。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文语义 | 图中编码 | Python 绘图入口 |
|---|---|---|
| 逻辑芯粒与本地内存芯粒组成 die，多个 die 通过 NoI 互连 | 灰色大矩形与蓝灰窄矩形配对；紫线连接相邻 die，省略号延伸阵列 | `mesh()`、`legend()` |
| 序列切片与注意力头决定 die 的两个坐标 | 橙色横框标出沿列变化的 HP 组，蓝绿色竖框标出沿行变化的 CP 组 | `LAYOUT["die_rows"]`、`DIE_LABELS` |
| 第 (i, j) 个 die 保存第 j 个头、第 i 个序列切片的 KV cache；QKV 权重沿 CP 复制，FFN 跨 die 切分 | 从阵列两角引出放大卡，用 Q/K/V 色块标记头归属，用 FFN 网格中的实色小格和底部 cache 条标记本地分片 | `detail_card()` |
| H-TP 将每个 KV 块分散到各 rank | 三行重复相同的窄色段；红色虚框跨过三行，表示选中一个块需读取多个片段 | `accesses()`、`LAYOUT["segments"]` |
| CP 让每个块完整驻留在一个 rank | 相同的九种颜色按 rank 分成三行，每个红框只包住一行中的完整色块 | `BLOCK_COLORS`、`bar()`、`dashed_frame()` |

## 可迁移改造点 · Adaptation guide

- **换硬件拓扑**　调整 `LAYOUT["die_rows"]` 与 `DIE_LABELS`，同步移动 `mesh()` 中的 NoI 连线、并行组框和放大引线。
- **换本地数据布局**　编辑 `detail_card()` 中的权重标签、FFN 网格和 cache 分片位置，用 `PALETTE` 统一其颜色。
- **换分片或选择策略**　在 `accesses()` 中修改 rank 行数、各行的块边界及红框范围。两幅访问图共用 `BLOCK_COLORS` 的顺序，使同一逻辑块在两种策略间始终可追踪。
- **换标注文字**　`FONTS` 控制字体，新标签默认使用自然字距。需要复现既有排版时，可在 `TEXT_METRICS` 中按标签与基线补充字形位置。

# 每步块选择与跨阶段缓存驱逐 · Per-step selection and staged cache eviction

**论文来源**　SPIMOE: Exploiting Hybrid Sparsity for Reasoning MoE Inference on Heterogeneous PIM Architectures，ICCAD 2026，第 4 页，图 8。  
**原图题注**　“Figure 8: Design of sparse attention algorithm.”  
**复刻验证**　939 × 750 px，ink_iou = 0.9953，mae = 3.28。

## 适用原文场景 · When to use

适合解释同一批数据在两种时间尺度上的去留决策。SPIMOE 指出，跳过某个 KV 块的注意力计算后，该块仍可能驻留在缓存中。上栏回答“这一步计算哪些块”，下栏回答“推理进行到这个阶段，哪些块还占用存储”。跨栏的 Update 箭头说明当前选择如何影响后续缓存管理。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文概念或图中步骤 | 视觉编码 | Python 绘制位置 |
|---|---|---|
| 将 KV 序列划分为与 SRAM 宏行宽对齐的块 | 连续的立体切片建立“块”这一决策单位 | `attention()` 中的 `kv-blocks` |
| 对每块做均值池化，得到代表键并用于块评分 | Pooling 方框连接 KV 切片与四格蓝色分数条 | `attention()` |
| 每步选择参与计算的块 | Sink、Local、Top-K 三路汇合为 Block Mask，掩码保留块序列的位置 | `hybrid-selection` 分组与掩码色序列 |
| 块的最近使用情况参与缓存更新 | Update 箭头落向生成阶段，括线标示按最后使用步骤排序的范围 | `eviction()`、`eviction-decisions` |
| 在推理阶段边界驱逐缓存以节约存储 | 黄色锁表示固定，绿、灰分别表示活跃与非活跃，红叉表示已驱逐。橙色锁突出初始摘要，结束行保留三个绿色关键块 | `ROWS`、`cell()`、`lock()`、`legend()` |

## 可迁移改造点 · Adaptation guide

- **替换选择策略**时，修改 `attention()` 中的策略名称、分支连线、分数和掩码色序列，使最终掩码与示例选择一致。
- **替换缓存策略**时，先在 `ROWS` 中定义各阶段的状态顺序，再同步修改 `eviction()` 中的活跃区间、阈值箭头和关键块数量标注。`EDGE_OFFSETS` 用于原图的细微对齐，新图使用等宽块时可清空。
- **调整版面**时，在 `LAYOUT` 中更改画布、面板和单元格尺寸，并随之移动标签和连线锚点。`PALETTE` 控制状态颜色，`FONTS` 控制标题、正文与注释字体。保留锁与叉两种形状编码，便于在灰度输出中识别固定和驱逐。

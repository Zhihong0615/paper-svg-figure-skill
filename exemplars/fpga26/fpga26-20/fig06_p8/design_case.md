# 因果注意力调度对照图 · Attention schedule comparison

**原型**　用得分矩阵说明计算顺序，再用逐次迭代的装载与计算表解释两种调度的差异。

**论文**　Ye Qiao 等，*TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs*，FPGA 2026，第 8 页。原始图注为 “Figure 6: Attention Schedules Comparison”。

**复刻验证**　2141 × 619 px。Ink IoU **0.9492**，MAE **4.10**（0–255 色阶）。`paper_context.md` 给出图注与分图标题，以下调度细节取自图中可见的标注。

## 适用原文场景 · When to Use

当段落需要解释“为什么改变遍历顺序能省掉某些计算或访存”时，可采用此图式。例如，先指出因果掩码使上三角分数无效，再展示常规调度在哪些迭代仍计算这些分数，最后用逆序调度说明一次装载的键和值如何供多个查询使用。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 语义 | 图中编码 | Python 入口 |
|---|---|---|
| 因果掩码限制可用的键 | 两个 8 × 8 矩阵共用坐标，橙色上三角标出未来位置 | `score_maps()`、`PALETTE["mask"]` |
| 从按查询遍历改为按键值遍历 | 横向分段箭头与纵向分段箭头并列，外侧单向箭头给出遍历次序 | `score_maps()`、`arrow()` |
| 四个并行计算位置，部分结果无效 | 常规调度保留四列 Compute，对应掩码位置的乘积加红叉 | `naive_schedule()`、`LANES`、`cross()` |
| 逆序执行，复用当前键值 | 同一行只列一组 k、v 装载，多个计算格沿用同一下标，颜色跟踪不同查询 | `reverse_schedule()`、`cell()`、`symbols()` |
| 长序列只展示代表性迭代 | 首尾迭代、中间省略号与分式编号共同交代时序 | `naive_schedule()`、`reverse_schedule()`、`fraction()` |

## 可迁移改造点 · Adaptation Guide

- **换问题规模**　用 `LAYOUT` 调整矩阵维度、网格间距、表格位置和单元格尺寸。若改动并行度，须同步修改两张调度表的示例行、计算列、箭头分段与迭代公式。
- **换数据依赖**　在 `score_maps()` 中重定义掩码区域，在 `naive_schedule()` 中更新红叉判定，并在 `reverse_schedule()` 中编排新顺序。检查每个被划去的单元格都能对应到矩阵中的无效位置。
- **换操作与叙述**　在 `symbols()` 的输入中替换操作数及下标，用 `LANES` 和 `PALETTE` 维持跨行颜色关联。在 `annotations()` 中更新作者、比较结论与分图标题，按新文案调整词组起点。

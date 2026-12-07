# 动态图负载均衡分配 · Dynamic graph workload allocation

**来源**　DiTile-DGNN: An Efficient Accelerator for Distributed Dynamic Graph Neural Network Inference，ISCA 2025，图 4。  
**原图图注**　“Figure 4: An example of workload balance optimization.”  
**复刻指标**　1049 × 301 px，ink_iou = 0.9440，mae = 4.32。

## 适用原文场景 · When to use

当论文需要解释“一个顶点为何被分到这个计算组”时，可用这套横向布局，把图快照、逐点负载、调度优先级和分配结果放在同一条阅读路径上。读者可以沿顶点 C 核对全过程：四个快照中的负载为 7、10、10、7，总和为 34，排序第一，最终在两个时间段分别进入 BDW₃ 和 BDW₄。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | 对应源码 |
|---|---|---|
| 动态图包含多个快照 | 用大括号聚合四幅小图；同一顶点保持颜色与字母，红线标示图中突出的新增连接 | `SNAPSHOTS`、`PALETTE`、`draw_graphs()` |
| 顶点负载取决于各快照中的感受野 | 每行一个顶点，四个时间列列出局部负载，末列给出总和；G 在前两列留空，对应快照中尚未出现 | `WORKLOADS`、`draw_tables()` |
| 按计算需求降序确定分配优先级 | 中表将 C、A、E、F、B、D、G 依次列为第 1 至第 7 名，与左表共享顶点字母 | `totals`、`ranking` |
| 将排序后的顶点轮询分配至计算单元，并结合时间分组 | 右表每行一个 BDW 组；V 的上标给出快照编号，下标给出顶点集合。A、B、F 所在组在后两个快照中增加了 G | `GROUPS`、`mathlabel()` |
| 从输入图走向调度结果 | 三枚黄色右箭头串联相邻阶段；表头分别指出当前读数、顺序与结果 | `flow-arrows`、`LAYOUT` |

## 可迁移改造点 · Adaptation guide

- **替换数据**　修改 `WORKLOADS` 即可重算总负载与降序名次，用 `None` 表示顶点缺席。将新调度器产生的快照区间和顶点集合写入 `GROUPS`。
- **替换拓扑**　修改 `SNAPSHOTS` 中的面板和顶点位置，在 `draw_graphs()` 更新各快照的边与高亮条件；用 `PALETTE` 维持跨图身份一致。
- **调整版式**　顶点数或快照数变化时，同步调整 `LAYOUT` 的网格线与 `draw_tables()` 的列中心和行基线。更换字体时从 `FONTS` 和 `TYPE_STYLES` 入手；`OPTICAL_METRICS` 保存本图标签的字宽和基线微调。

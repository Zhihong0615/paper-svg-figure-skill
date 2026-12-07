# KV 缓存分区与解码负载对照图 · Partitioning and decode activity

**图式**　固定一组目标簇，比较两种数据分区策略下各模块的参与情况。  
**来源**　*NELSSA: A GPU-PNM Heterogeneous System for Mixed-Length LLM Serving via Length-based Request Placement*，MICRO 2026，Fig. 7，p. 8。  
**原图注**　“Fig. 7. KV cache partitioning strategies for multi-PNM development: (i) head-wise and (ii) cluster-wise.”  
**复刻指标**　1024 × 531 px，ink_iou = 0.9371，mae = 3.50。

## 适用原文场景 · When to use

当论文需要解释“切分维度如何影响稀疏访问时的负载分布”时，可以用这一图式。左侧画出完整 KV 缓存，中列比较按头和按簇放置，右列给同一组目标簇着色。读者可以直接看到每个 PNM 在这次 decode 中是否参与计算。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| KV 缓存由多个簇组成 | C0、C1 等沿水平方向排列，竖向和斜向括号分别标出头数与头维度 | `source_cache()`、`source_edges` |
| 按头切分时，各模块处理相同目标簇，各自负责部分头 | 每个 PNM 对应一层薄片，右上四层在相同列出现橙色 | `head_partition()`、`head_rows`、`active_heads` |
| 按簇切分时，完整簇保存在一个模块内，保留较大的访问粒度 | 下排每个 PNM 持有一组完整高度的簇，各组之间留白 | `cluster_partition()`、`cluster_edges` |
| 稀疏选择可能使工作集中在少数模块 | 右下四组依次选中 1、0、2、0 个簇，三个可见面的橙色明暗变化维持立体感 | `active_clusters`、`prism()`、`PALETTE` |

## 可迁移改造点 · Adaptation guide

- **选择模式**　将全局目标列索引写入 `LAYOUT["active_heads"]`，再按模块把同一组目标换算为组内索引，写入 `active_clusters`。两者均从零开始编号。
- **硬件拓扑**　用 `module_names`、`head_rows` 和 `cluster_edges` 设置模块名称、层数与分组。在 `head_edges` 和 `source_edges` 中调整簇边界，并同步修改标签位置。
- **术语与颜色**　修改 `source_cache()` 的维度名、`word_line()` 调用处的标题及词起点，以及 `PALETTE` 中三个激活面的颜色，使同一颜色在两种布局中始终指向同一状态。

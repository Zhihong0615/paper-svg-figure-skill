# 从边索引到特征分组存储 · Indexed feature gather

**图式原型**　多路边索引 FIFO → 特征缓冲区 → 分组特征存储。橙色沿一个示例条目贯穿三个阶段，读者可以追踪一次特征访问。

**论文来源**　*GraphLeap: Decoupling Graph Construction and Convolution for Vision GNN Acceleration on FPGA*，FCCM 2026，Fig. 3。

**原图图注**　“Fig. 3: The Gather Module, responsible for obtaining node and co-node features in preparation for graph convolution in the Feature Update Engine.”

**复刻指标**　1004 × 454 px；ink_iou = 1.00，mae = 1.40。

## 适用原文场景 · When to use

当段落解释“图卷积开始前，硬件如何按边索引取得节点及相邻节点的特征”时，可用此图并列展示索引顺序、特征读取和目标存储布局。图注给出模块职责，下表中的索引示例与维度符号取自图面。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 语义或图面信息 | 视觉编码 | draw.py 中的位置 |
|---|---|---|
| Gather Module 为后续 Feature Update Engine 准备输入 | 浅橙色圆角框界定模块范围，框内从左向右读取 | `enclosure`、`feature-access` |
| node 与 co-node 的索引关系 | 每行固定节点 i，首格橙色 (i,i)，蓝色 (i,j) 列出其余边索引 | `EDGE_INDICES`、`draw_fifos()` |
| 按索引取得特征 | 橙色折线从首行索引连至 Feature Buffer 顶行；横纵双箭头标示 D 与 N | `feature-access`、`draw_stack()`、`dimensions` |
| 特征进入分组存储 | 橙色箭头指向 Feature Banks 的第 0 行；k 与 D/H 标出单组形状，×H、点列及 ×n 表示重复结构 | `feature-banks`、`dimensions` |

## 可迁移改造点 · Adaptation guide

- 替换 `EDGE_INDICES` 中各节点的邻接序列，并在 `LAYOUT["row_tops"]` 中为每行指定纵坐标。调整 `cell_w` 和 `cell_h` 可容纳更长的索引。
- 修改 `LAYOUT["buffer"]` 和 `LAYOUT["banks"]` 的位置、宽、高和示意行数。布局变化时同步移动 `draw()` 中的访问箭头端点、维度线与标签。
- 在 `PALETTE` 中统一更换队首条目、其他条目与访问路径的颜色；通过 `FONTS` 调整模块名称与数学标注的字族。

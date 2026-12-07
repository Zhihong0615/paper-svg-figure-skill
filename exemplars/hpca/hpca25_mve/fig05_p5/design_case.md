# 维度树与物理通道映射 · Dimension tree and SIMD lane mapping

**来源 / Source**　*Multi-Dimensional Vector ISA Extension for Mobile In-Cache Computing*, HPCA 2025, Fig. 5, p. 5.

**Caption**　“Fig. 5. Physical SIMD Registers. Efficient dimension-level masked execution masks off leaves under a node in the highest dimension of the tree (iterations of the outer-most loop).”

**复现精度 / Fidelity**　855 × 371 px，ink_iou = 0.9650，mae = 3.84。上方节点沿用原图裁切范围。

## 适用原文场景 / When to Use

当段落同时解释“多维索引如何落到连续的物理通道”与“一次掩码操作影响哪些通道”时，可并置逻辑阵列和索引树。读者从左侧逐行读取 a–f，在右侧叶节点找到同一序列，再沿父子连线确定每个外层索引控制的范围。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | 对应实现 |
|---|---|---|
| 多维逻辑寄存器 | 两张错位的 3 行 × 2 列紫色网格表示两个外层切片 | `logical()`、`planes`、`rows`、`columns` |
| 维度长度与嵌套迭代 | 每个橙色外层索引下接三个蓝色中层索引，每个中层索引下接两个绿色叶节点 | `physical()`、`branches`、`arrow()` |
| 逻辑元素映射到一维 PR | 前层网格与底部通道复用 a–f，底部蓝色箭头标明映射方向 | `values`、`captions()` |
| 逐通道谓词执行的粒度 | 每个独立的绿色叶框对应一个可单独屏蔽的 SIMD 通道 | `physical()` 中的 lane 矩形 |
| 最高维度的掩码位控制一次外层迭代 | 索引 [1] 及其后代置于同一灰底点划线框内，连线和节点统一淡化，保留全部六个叶框 | `masked-subtree` 组、`PALETTE` 的 masked 配色 |

## 可迁移改造点 / Adaptation Guide

- **更换数据与形状**　用 `LAYOUT["values"]` 定义网格与叶节点共用的标签。修改维度长度时，同步调整网格分界、`branches` 的父子关系、行列索引计算和维度标注。
- **更换屏蔽范围**　在 `physical()` 中将灰底框与淡色样式移到要屏蔽的父节点及其全部后代，保留叶节点的位置，使读者能核对物理通道顺序。
- **调整版面**　用 `LAYOUT["canvas"]` 和 `LAYOUT["crop"]` 控制画布及可见范围，随节点位置调整虚线分组框与底部括线。字体和色值分别集中在 `FONTS` 与 `PALETTE`。

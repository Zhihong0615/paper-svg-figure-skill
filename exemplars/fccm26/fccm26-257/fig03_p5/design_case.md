# 分块并行超向量编码器 · Chunk-parallel hypervector encoder

**论文**　*ImageHD: Energy-Efficient On-Device Continual Learning of Visual Representations via Hyperdimensional Computing*，FCCM 2026。  
**图注**　“Fig. 3. Hyperdimensional Encoding Unit (HEU)”  
**复刻验证**　1135 × 562 px，ink_iou = 0.9990，mae = 3.53（RGB 取值 0–255）。浅灰底板也计入 ink_iou，细线和字形的差异可在 `compare.png` 中查看。

## 适用原文场景 · When to Use

当架构段落需要同时解释“每个特征从哪里取数”和“多个特征如何归并成一个超向量”时，可沿数据流从左向右排布。保留完整查找表与当前处理块的尺寸对照，读者就能辨认存储容量、并行计算范围和累加层次。所给论文上下文仅含图注，以下细节来自图中标注。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 图中概念 | 视觉编码 | Python 实现 |
|---|---|---|
| Features x | 十二个特征纵向排列，细框选中 x₄ 至 x₇，灰色折线分别连接两张表 | `features()` |
| Level / Position Table Buffer | 蓝色与橙色区分两种查找表，虚线框圈出部分列；右侧同色小矩阵表示取出的块 | `memories()`、`matrix()` |
| Bitwise XOR → Bound HV Chunk Buffer | 两个块从上下送入四行四列 XOR 阵列，结果传入黄色缓冲区 | `bind()`、`bank()` |
| Adder Tree → Local Acc | 四个黄色输入两两相加，再汇合为绿色局部结果；实线与虚线标出多路连接 | `reduction()`、`adder()` |
| Global Acc → Threshold → HV | 回路把全局累加值送回加法器，阈值单元连接底部二进制输出条 | `accumulate()` |

## 可迁移改造点 · Adaptation Guide

- **存储布局**　在 `LAYOUT` 中调整两张表及分块缓冲区的边界。`table_cols` 控制表宽方向的格数，`rows_per_shade` 控制每个色带包含的行数。
- **数据类别**　在 `PALETTE` 中替换 `level`、`position` 和 `bound` 色阶，使同类数据在取出、运算和归并之间保留一致的颜色线索。
- **并行度与归并**　改变处理路数时，同步调整 `lanes`、`features()` 的取数线、`bind()` 的算子排布和 `reduction()` 的树结构。输出示例位串由 `accumulate()` 中的 `bits` 指定。

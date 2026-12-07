# 同一张量的两种展开与分块复用 / Tensor unfolding and tile reuse

**图式 Archetype**　先用张量收缩确定操作数，再把同一组非零元按两种索引顺序排列，最后用一对重复访问说明分块边界如何影响复用。

**论文 Source**　*TensorPrism: Rethinking Sparse High-Order Tensor Acceleration via Co-Occurrence Graph*，ISCA 2026，Fig. 2。

**原图注 Caption**　“Fig. 2. The impacts of matrix tiling on different unfolding modes: (a) Two matrices across different unfolding modes, and (b) Traditional matrix partition in two different unfolding ways.”

**复刻验证**　993 × 702 px，ink_iou = 0.9622，mae = 3.19。

## 适用原文场景 / When to Use

当论文需要解释“相同的非零元为什么会产生不同的访存行为”时，可让读者沿着一个具体坐标追踪。左侧对照两种展平顺序，右侧显示同一对访问落在同一块内或跨越分块边界。适合解释索引乘积、行指针开销和时间局部性之间的关系。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| A 沿 K 与 B 收缩，保留 I、J、L | 顶部立方体、薄片、结果立方体依次排列，括号标明各维 | `contraction()`、`tensor()`、`equation()` |
| (i,j) 合并为索引，非零元总数保持不变 | 左侧将复合索引横排，右侧将其竖排。两种顺序保留每个非零元的颜色和 K 位置 | `FIBERS`、`ORDERS`、`unfold()`、`tiles()` |
| 再次访问同一稠密操作数行的距离受行序影响 | 追踪 (I₀,J₀) 与 (I₂,J₀) 在 K₀ 列的着色格。JI 顺序中两格同块，绿色短弧相连。IJ 顺序中两格跨块，红色长弧穿过分界线 | `tiles()` 的点划线与 `annotations()` 的框、弧线 |
| 复合维令指针元数据规模从 O(I+J+K) 变为 O(IJ+K) | 右侧黄色输出沿复合维延伸，“Size explosion”提示规模来源。复杂度来自论文叙述，图中网格展示索引关系 | `LAYOUT["tile_C"]`、`tiles()`、`annotations()` |

## 可迁移改造点 / Adaptation Guide

- **换数据与行序**　编辑 `FIBERS` 中每个 (i,j) 对应的 K 方向单元序列，再用 `ORDERS` 给出两种排列。核对左右面板中同一坐标的颜色，再选择要追踪的访问对。
- **换分块策略**　在 `tiles()` 中调整当前五行与四行的切分、对应稠密操作数的行数及 K 标签。同步移动点划线和 `annotations()` 的高亮框、箭头端点。
- **换版面与符号**　通过 `LAYOUT` 平移矩阵或调整格宽，通过 `PALETTE` 与 `FONTS` 统一配色和字体。更换维度时同步更新 `ij()`、`equation()` 与 Einsum 标签。

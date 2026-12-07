# 从内存到 SIMD 通道的步长映射 · Strided load mapping

**出处**　*Multi-Dimensional Vector ISA Extension for Mobile In-Cache Computing*，HPCA 2025，Fig. 3，p. 4。

**原图注**　“Fig. 3. loading from (a) 2D memory layout to (b) 3D logical registers, mapped to (c) the SIMD lanes of flattened-out physical registers by MVE controller.”

**复现指标**　971 × 558 px，ink_iou = 0.9369，mae = 3.47。

## 适用原文场景 · When to use

当段落需要解释“一条加载指令如何把源元素分配到多个计算通道”时，可并置内存、逻辑寄存器和物理寄存器三种视图。本文的帧内预测示例中，9 个源元素占用 18 个通道。读者可以追踪蓝色的 [0]，看到它在内存中出现一次，在逻辑平面中上下重复，最终落在物理寄存器的第 1 和第 4 条通道。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| 二维输入 | 3 × 3 方格按行编号 [0] 至 [8]。蓝、橙、绿区分行，同色的三档明度区分列。 | `memory()`、`cell()`、`PALETTE` |
| DIM0 长度 3、步长 1 | 同一平面内横排三个连续编号，底部弯箭头对应横向访问。 | `logical()`、`dim0-turn` |
| DIM1 长度 2、步长 0 | 平面内上下两行具有相同编号和填色。左侧弯箭头与步长标注解释这次复制。 | `LENGTHS[1]`、`STRIDES[1]`、`dim1-turn` |
| DIM2 长度 3、步长 3 | 三个错位平面沿深度方向依次对应 [0–2]、[3–5]、[6–8] 三行源数据。 | `LAYOUT["planes"]`、`dim2-turn` |
| 控制器将逻辑寄存器展平 | 底部单行保留编号与颜色，每组三个相邻元素重复两次。下方括线标出全部 18 条 SIMD 通道。 | `physical()`、`LAYOUT["lane_blocks"]`、`LAYOUT["brace"]` |

## 可迁移改造点 · Adaptation guide

- **换访问模式**　按新步长计算源索引，同步修改 `logical()` 与 `physical()` 传给 `cell()` 的索引。用 `LENGTHS`、`STRIDES` 更新维度标注。零步长维的每次重复应指向同一源元素。
- **换矩阵大小**　调整 `memory()` 的行列循环与位置表、`cell()` 的索引分解，以及 `ROWS` 和 `PALETTE`。增减平面时同步更新遮挡顺序与箭头位置。
- **换版面**　在 `LAYOUT` 中调整格宽、平面原点、通道组起点及括线范围。标题和注释的字号由 `FONTS` 统一控制。

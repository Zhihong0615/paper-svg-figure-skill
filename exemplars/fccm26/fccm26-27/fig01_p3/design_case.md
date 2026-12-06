# 设计例：多层级硬件架构全景图 (Multi-Level Hierarchical Zoom Architecture)

- **出处论文**：AIE4ML: An End-to-End Framework for Compiling Neural Networks for the Next Generation of AMD AI Engines (IEEE FCCM 2026)
- **原图文件**：`target.png`
- **复刻源码**：`draw.py` → `replica.svg`
- **1:1 验收指标**：`ink_iou = 0.9145`，`MAE = 3.28`，`pixel_match(≤30) = 97.22%`

## 1. 原文图注 (Caption)
> Fig. 1. Overall hardware design of AIE4ML. Left: Blocked layer kernel using the aie::mmul API and the 2×2 accumulator scheme, shown here with an illustrative ⟨2, 4, 4⟩ tile size. Middle: Layer-level scaling using cascade rows and input broadcasting to distribute inputs and combine partial sums across the AI engine array. Right: Cross-layer pipelining through memory tiles, which provide zero-padding, re-tiling, and activation distribution to enable fully on-chip multi-layer execution.

## 2. 原文核心论述摘录 (Paper Prose)
1. **Kernel level**: The `aie::mmul` class template is parameterized by `(M × K × N)`. In our linear layer kernel, we compute two input tiles (rows of A) against two weight tiles (columns of B) per iteration, producing a 2×2 accumulator block.
2. **Layer-level scaling**: Large layers exceed a single AIE tile. Dot-product accumulations propagate west-to-east through dedicated cascade ports, while cascade rows are replicated north-south with input broadcasting across columns.
3. **Chip-level pipelining**: Multiple layer graphs (`Graph 1`–`Graph 4`) execute concurrently on the 2D AIE array, exchanging activations through on-chip `Memory tiles` and external `PLIO`.

## 3. 适用场景 (When to Use)
原文按“微观计算核 → 中观阵列并行/数据流 → 宏观芯片级多阶段流水”三层递进介绍硬件架构时。

## 4. 原文语义 → 视觉元素映射 (Text-to-Visual Mapping)
| 原文要表达的语义 | 对应的视觉设计手法 |
| :--- | :--- |
| 三层抽象递进 (Kernel → Layer → Chip) | 左→中→右 3 个虚线圆角大框，用带弧度的点状放大箭头串联 |
| 微观模块与宏观实例的对应关系 | 用统一的点状填充纹理 (dot pattern) 标记被放大的单个 AIE tile 与 Graph 1 |
| 不同方向/语义的数据流（输入广播 vs 级联累加 vs 输出） | 按数据流语义分色：蓝色垂直输入广播箭头、黄色水平级联累加箭头、红色右侧输出箭头 |
| 矩阵分块与乘法累加映射 | 浅粉/浅蓝/浅黄网格矩阵 + 细点线把分块映射回计算核内的 `MTile/KTile/NTile` 框 |

## 5. 迁移到自己论文的改造指南
修改 `draw.py` 中的 `PALETTE`、各阶段标题、tile 网格行列数及公式标签，即可直接迁移到任何脉动阵列 / NPU / CGRA / FPGA 加速器总览图。

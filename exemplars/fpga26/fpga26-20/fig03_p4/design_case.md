# 双阶段查表矩阵乘数据流图 · Two-stage lookup-table matmul

**论文来源 / Source**　Ye Qiao et al., *TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs*, FPGA ’26, Fig. 3, p. 4.

**原图注 / Caption**　“Figure 3: High Level Dataflow of TLMM (𝐺= 3,𝑇= 3,𝑄= 3)”

**复现指标 / Raster comparison**　1030 × 819 px，ink_iou = 0.9802，mae = 4.21（RGB 取值 0–255）。

## 适用原文场景 / When to use

当论文需要解释“权重预先编码后，一批激活如何建表、多个索引如何并行寻址、返回值如何汇成输出”时，可用这一图式。上方横条表示激活流，右侧矩阵表示权重分组，左下计算区展示两路数据汇合的位置。同色跨区对应同一张表，读者可以沿一个颜色追踪一次查表。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文中的概念 | 图中的表达 | 对应绘图结构 |
|---|---|---|
| 从 FIFO 取出 T × G 个激活建表 | 横条的红框跨 9 格，每 3 格换色；G、T 的双箭头分别标出组和整个窗口 | `STREAM`、`setup()` |
| 并行预计算 T 张表 | 每组激活经浅橙箭头送入加减单元，下接同色 TL table | `LAYOUT["lanes"]`、`online()` |
| 离线将三值权重按 G 个一组编码 | 右侧逐格保留 −1、0、1 的示例；每 G 行构成一个色带，一列覆盖 T 个组 | `WEIGHTS`、`array_grid()`、`offline()` |
| 每次取 Q 个索引向量并行寻址 | 红框选中相邻 Q 列；三条折线将对应色带连回表端口 | `Q`、`index-routing` 分组 |
| Q × T 个结果送入 INT32 累加器 | 每张表下方的箭头代表 Q 个返回值；累加器及输出行缓冲区上下排列 | `lookup-lane-*` 分组、`online()` |
| token、建表、查表按不同层次迭代 | 虚线空心箭头标明循环方向，格子上的红框表示当前处理窗口 | `loop()`、`dimension()` |

## 可迁移改造点 / Adaptation guide

- **替换算例。** 编辑 `STREAM` 和 `WEIGHTS`，使每列权重含有 T × G 行，再用 `G`、`T`、`Q` 指定分组、表数与取数宽度。此复现采用图注和图中的 G = 3；正文调度段另写 G = 4。
- **调整并行度。** `array_grid()` 根据数据生成格子、配色和取数框。改变表数时，在 `online()` 同步增减表的位置、加减单元和总线路径，并在 `setup()` 与 `offline()` 对齐尺寸标注。
- **调整版式。** `LAYOUT` 控制画布、格距、矩阵原点与计算区尺寸。`PALETTE`、`COLORS` 和 `FONTS` 控制填色、分组色序与字体。移到新论文时同步替换页眉署名及其字距。

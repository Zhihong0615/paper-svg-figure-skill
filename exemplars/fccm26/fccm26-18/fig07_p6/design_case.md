# 整机数据通路与双侧单元放大图 / Datapath with two unit-level views

**论文来源**　《LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs》，FCCM 2026，图 7。

**原图图注 / Caption**

> Fig. 7. The LUTLinear Engine (b) performs all linear projections with bandwidth-aware parallel centroid search units (BPCSU) and 2D lookup table prefix-sum (2D-PSum) engines. The accumulator and dequantizer is used to aggregate and convert results to FP32. (a) BPCSU uses distance PEs (dPE) and a reduction tree to find the nearest centroids, with parallelism determined by the allocated memory bandwidth. (c) 2D-PSum retrieves centroid indices, gathers rows from the lookup tables, expands them with multiplexers, and performs SIMD addition before cascading to the next engine.

**复刻指标**　2163 × 649 px，ink_iou = 0.9397，mae = 3.00。

## 适用原文场景 / When to use

当架构描述既要交代计算单元如何协作，又要解释各单元内部如何并行时，可用中间面板展示接口，两侧分别展开实现。本例中，沿一行读可追踪最近质心索引的传递，沿绿色列向下读可追踪部分和的级联。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 图中编码 | draw.py 中的位置 |
|---|---|---|
| 输入向量广播到多条流水链，各链并行计算距离 | (a) 红色输入条经分支线进入三行蓝色 dPE，灰度条表示送入各 PE 的质心 | `search_detail`、`CENTROIDS` |
| 各链输出局部最小距离与索引，再归约得到最终索引 | (a) 黄色箭头连接链内 dPE，链尾连入两级 argmin | `search_detail`、`broad_arrow` |
| 每个 BPCSU 向配对的 2D-PSum 提供质心索引 | (b) 同一行蓝、绿模块之间以黑色箭头相连，首行标注 Idx FIFO | `engine`、`engine_rows` |
| 部分和跨引擎级联，累加后转为 FP32 | (b) 绿色向下箭头与加法符号贯穿多行，底端接 Accumulator 和 Dequantizer | `engine` |
| 查表行寄存器复制以减小扇出，权重索引控制数值选择 | (c) LUT 缓冲区下方成对排列行寄存器，权重索引寄存器的黄色箭头指向紫色多路选择器 | `psum_detail`、`register_columns` |
| 扩展结果与前级部分和相加，送往下一引擎 | (c) 两个输出寄存器汇入 SIMD Adder，绿色箭头标出跨引擎传递方向 | `psum_detail` |

## 可迁移改造点 / Adaptation guide

- 改变流水链示意规模时，调整 `LAYOUT` 中的 `dpe_columns`、`dpe_rows` 和对应的 `CENTROIDS` 色表，并移动链尾归约箭头。
- 改变引擎通道数或寄存器组数时，调整 `engine_rows` 或 `register_columns`，同步修改纵向级联、读端口和放大引线的端点。
- 替换模块时，在三个面板函数中修改标签和连接关系。沿用 `PALETTE` 中概览模块与放大框的同色边线，可保留跨面板对应关系。字体由 `FONTS` 统一指定。

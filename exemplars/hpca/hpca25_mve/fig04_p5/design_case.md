# 行指针、逻辑维度与物理通道 / Row pointers to SIMD lanes

**论文来源 / Source**　*Multi-Dimensional Vector ISA Extension for Mobile In-Cache Computing*, HPCA 2025, Fig. 4, p. 5.

**原图图注 / Caption**

> Fig. 4. Random memory access of h2v2 Upsample kernel: loading from (a) random row pointers to (b) 4D logical registers. (c) shows the SIMD lanes of the flattened-out physical registers.

**复刻指标 / Fidelity**　1045 × 460 px，ink_iou = 0.9573，mae = 4.36。顶部 DIM0 和 DIM3 的标题按参考截图的可见范围裁切。

## 适用原文场景 / When to Use

当论文需要解释“外层按指针选基址，内层按固定步长取数”，并且读者还需要知道数据最终落在哪些 SIMD 通道时，可采用此图式。libjpeg 的 h2v2 上采样就是一例：每行单独分配，每个源像素在水平、垂直方向各复制两次。沿图追踪蓝色的像素 [0]，可从一个源单元一直数到底部四个同值通道。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| 每行有独立基址 | 三个深色 P[i] 方块各以虚线箭头指向一行，蓝、黄、绿标记来源 | `ROWS`、`source_rows()` |
| DIM0 水平复制，stride 0 | 同一平面中，横向相邻两格具有相同编号和底色 | `logical_register()` 的列循环 |
| DIM1 读取下一像素，stride 1 | 从平面的上排移至下排，索引加一，同一色系换色阶 | `2*row+r`、`PALETTE` |
| DIM2 垂直复制，stride 0 | 前后错位的两个平面包含同一组数值，底部弯箭头连接两层 | `rear`、`front`、`dimension_arrows()` |
| DIM3 通过随机基址换行 | 三个平面组对应三个源行，跨组弧箭头配合 Random Stride 注释 | `ROWS`、`logical_register()` |
| 四维逻辑寄存器展平 | 24 个连续通道保持来源色。蓝色的 [0][0][1][1] 重复两遍，黄、绿组沿用相同次序 | `LANE_PATTERN`、`physical_register()` |

## 可迁移改造点 / Adaptation Guide

- **换数据来源**　修改 `ROWS` 的颜色族、源行纵坐标及前后平面原点。在 `PALETTE` 中同步设置指针、描边和两种像素的填充色。
- **换访问模式**　先在 `logical_register()` 中更新平面数量、行列循环及各维长度与步长，再按相同遍历次序填写 `LANE_PATTERN`。用一个输入索引核对它在逻辑平面和通道条中的出现次数。
- **换版式**　调整 `LAYOUT` 中的画布、单元尺寸和通道宽度，再定位弯箭头与底部括线。通道总数由源行数和模式长度相乘得到。完整展示维度标题时，同步下移标题并调整 `annotation_crop_y`。

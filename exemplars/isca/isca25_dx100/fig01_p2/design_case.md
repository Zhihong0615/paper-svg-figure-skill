# 硬件层次展开与请求重排 · DRAM hierarchy and access reordering

**来源 / Source** — *DX100: A Programmable Data Access Accelerator for Indirection*, ISCA 2025, Figure 1, p. 2.

**原图图注 / Caption** — “Figure 1: (a) DDR4 DRAM organization, (b) memory access reordering technique for improving row buffer hit rate.”

**复现精度 / Fidelity** — 938 × 993 px · ink_iou = 0.9905 · mae = 3.85（RGB 通道，0–255）。

## 适用原文场景 / When to Use

当段落先解释存储器的组织方式，再说明调度顺序如何影响行缓冲命中率时，可采用这种双面板图。上图回答“请求最终落在哪一行”，下图让读者沿连线核对“哪些请求可以连续发往同一行”。七个请求构成一个可逐项检查的例子。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应代码 |
| --- | --- | --- |
| 多个 channel、rank、bank group 与 bank 可独立处理请求 | 并排的 Channel 框内嵌 Rank。下方用倾斜网格表示 bank，用端点编号与省略点表示中间成员 | `hierarchy()`, `bank()` |
| 每个 bank 由二维 DRAM 阵列组成 | 从 bank 指向放大图的黑箭头，将倾斜网格对应到可逐行、逐列读取的正面网格 | `detail()`, `LAYOUT["array"]` |
| 激活一行后可从行缓冲中选列读取 | 青色行与同色 Row-Buffer 呼应。列译码器下方的蓝框表示选出的数据 | `cell-array` 与 `row-buffer-and-column-selector` 两个 SVG 组 |
| 间接访问 A[B[i]] 将请求映射到不同行 | 绿色数字框表示索引，折线连接到访问目标，目标框的描边颜色表示所属行 | `stage()`, `ACCESS_COLORS` |
| 控制器调整发出顺序以复用已打开的行 | 上下两栏保留同一套颜色。下栏先发出索引 1、4 对应的两个蓝色请求，接着处理橙色和紫色请求 | `STAGE_DATA` 中的 `order`、`slots` |

## 可迁移改造点 / Adaptation Guide

- **替换层次结构**：在 `LAYOUT` 调整通道、bank 与细节面板的位置，在 `hierarchy()` 同步修改端点编号和标签。
- **替换行列选择**：在 `detail()` 一并修改高亮行、描边单元格、行缓冲中的对应列及输出箭头。用 `PALETTE` 统一管理各处颜色。
- **替换调度案例**：先用 `ACCESS_COLORS[index]` 定义每个请求的目标行，再用 `STAGE_DATA` 指定两种发出顺序。`slots[k]` 是第 k 个索引所连的目标框位置，`bends[k]` 控制该折线的转折高度。
- **表达窗口规模**：若新段落的重点是窗口容量，可保留少量示例请求，并在图注中标出实际窗口。本文讨论的常见窗口为 32–128 次访问，DX100 可扩至 16K 次访问。

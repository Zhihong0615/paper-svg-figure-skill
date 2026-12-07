# 数据布局与双阶段数据流并置 / KV layout and two-phase dataflow

**论文来源**　*Pimba: A Processing-in-Memory Acceleration for Post-Transformer Large Language Model Serving*，MICRO 2025，图 10，第 8 页。

**Figure caption**（已校正提取文本中的拼写与乱码）　“(a) KV cache data layout and (b) attention mode dataflow. M denotes a multiplier, A an adder, and D a dot product unit.”

**复现指标**　1031 × 480 px，ink_iou = 0.9400，mae = 3.77（RGB 通道，0–255）。

### 适用原文场景 / When to Use

当论文先解释张量如何分块并连续放入 DRAM 行，再解释各计算阶段如何读取这些数据、复用同一套运算单元时，可采用此图式。左图用一致的配色将逻辑分块对应到行缓冲区，右图固定算子位置，使读者能直接比较两阶段的连线。

### 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文中的概念 | 图中的可读线索 | Python 实现 |
|---|---|---|
| 沿 head dimension 划分适配 DRAM 列宽的子块，缓存随序列长度增长 | 上括号标出每行的 head dimension，右括号标出序列方向。0、1、m、n 和省略号表示选取的序列位置 | `cache_bank`、`brace`、`dots` |
| 子块组成块，在 DRAM 行内连续映射 | K 使用蓝色，V 使用绿色。下方 Row Buffer 重用相应色带，红色折返箭头指示访问顺序 | `buffer`、`PALETTE` |
| Score 阶段将 query 与各 key 向量点乘 | 左侧 Query 分支连接各 K 行。右侧 Row Buffer 与 qₜ 汇入 D，结果向下送至 Acc. | `cache_bank`、`phase` 的 score 连线 |
| Attend 阶段以归一化分数对 value 向量加权求和 | sₜ 与缓冲区数据输入 M，结果进入 A。Acc. 到 A 的回路表示累加 | `phase` 的 attend 连线 |
| 两阶段复用硬件 | 两图均保留相同位置的 M、M、A、D 和 Acc.，通过连线指示各自使用的单元 | 两次调用 `phase`，以 `LAYOUT["phase_spacing"]` 控制间距 |

原文中 score 阶段的中间结果还会送往 GPU 累加并执行 softmax。右图聚焦 PIM 侧数据流，attend 图的 sₜ 表示归一化后的分数。

### 可迁移改造点 / Adaptation Guide

- **换张量布局**时，修改 `cache_bank` 的行索引、名称和括号标注，并在 `LAYOUT` 中调整缓存列宽、行位置与缓冲区坐标。
- **换存储映射**时，同步修改 `PALETTE` 中逻辑缓存与物理色带的颜色，以及 `buffer` 的分段宽度和访问箭头转折点。
- **换计算阶段**时，先在 `phase` 内定义各阶段共享的单元及相对位置，再为每个阶段设置输入标签和有向折线的拐点。保留同一单元在不同阶段的位置，方便比较其用途。

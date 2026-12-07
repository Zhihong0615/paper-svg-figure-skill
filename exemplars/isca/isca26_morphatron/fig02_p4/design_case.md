# 交错子队列与流水级对齐图 · Interleaved sub-queues across pipeline stages

**来源**　Hanyang Xu et al., *Accelerator Polymorphism: Transcending Domain-Specific Architectures with Robotics*, ISCA 2026, Fig. 2, p. 4.

**原图注**　“Fig. 2: (a, b) Queue-centric SIMD and (c) vector execution and their correspondence to the Morpha Core pipeline.”

**复现指标**　1786 × 726 px，ink IoU **0.9158**，MAE **3.69**（RGB 取值 0–255）。93.09% 的像素在每个通道上的绝对误差均不超过 15。

## 适用原文场景 · When to use

当段落需要从“指令访问一个逻辑队列”解释到“多个流水级分别取数、计算并维护状态”时，可采用这一构图。上排用可手算的数据说明分配规则，中排把分配结果对齐到硬件，下排在相同的列中展示定长向量的分配。读者可沿一列追踪元素，也可沿水平方向阅读流水线。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中编码 | Python 入口 |
|---|---|---|
| 11 个元素按四路交错分配，维持各子队列内的次序 | 输入队列循环使用四色。第 0 列取 0、4、8，第 3 列仅取 3、7；加一后两列分别为 1、5、9 和 4、8 | `data_examples`、`queue_row` |
| 子队列共享 Q_ID，各级独立跟踪头尾和空状态 | 四列重复标注 Q_ID = 0，两端箭头标出 Head 和 Tail。末列较短，呈现可能先耗尽的子队列 | `queue_row`、`captions` |
| 操作数直接来自各级本地 scratchpad | 每个展开的执行级把 Queue Manager、地址选择器、叠放的 Sub-Bank 和 ALU 上下对齐，连线显示本级取数路径 | `execution_stage`、`stage_labels` |
| 动态队列需要在流水线内分配可变长度存储 | Memory Allocation Stage 中的蓝框包含 Packet Transcoder、DRAM 分配位图和片上 buddy tree，下方绿框放置静态 Iterator Table | `dynamic_addressing`、`buddy_tree`、`static_addressing` |
| 同一流水线支持定长向量执行 | 底排把 0–15 按相同跨距分为四组，每组恰有四个绿色单元。虚线延续上方列边界 | `data_examples`、`register_boundaries` |

## 可迁移改造点 · Adaptation guide

- **替换数据示例**　修改 `LAYOUT["queue_length"]` 和 `LAYOUT["vector_length"]`，单元编号由范围生成。修改运算示例时同步调整 `data_examples` 中生成第二行的表达式 `v + update`。
- **调整分组和列宽**　`queue_colors` 的长度决定交错步长。`queue_x`、`queue_second_y` 和 `vector_x` 控制各组位置。改列数时，配套调整 `captions` 中的 Q_ID 标签、虚线和总线端点。
- **替换硬件**　`execution_stage` 定义可复用的本级电路，`stage_names` 与 `stage_offsets` 命名和定位已展开的级。改变级间距时同步编辑跨级连线及标题位置。分配树的层次和节点坐标由 `buddy_tree` 的两个参数指定。
- **统一样式**　`PALETTE` 定义填充色与阶段标题色，`FONTS` 定义可编辑文本的 Linux 字体，`LAYOUT["stroke"]` 控制默认线宽。

# 并行处理单元快照与局部展开 / Parallel PE snapshot with datapath detail

**来源 / Source**　TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs，FPGA ’26，图 7。

**原图题注 / Caption**　“Figure 7: Design of Fused Attention at Iteration Step 4 (𝑁PE = 4)”

**复现指标 / Fidelity**　1138 × 571 px，ink_iou = **0.9863**，mae = **4.10**。

## 适用原文场景 / When to use

当段落解释“在某一拍，各 PE 驻留哪些 token、共享哪些输入，以及如何更新局部状态”时，可用多行数据通路固定这一时刻。TeLLMe 用第 4 步展示四个不同的 query 同时与同一个 key 运算，再展开其中一个累加单元，说明它如何使用 value 并保存跨迭代的状态。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| 四个 PE 分别驻留 q_N 至 q_(N−3) | 四行各有绿色 query 卡片和独立下标，输入口以分支线连接各行 | `LAYOUT["query"]`、`token()`、`main_routes()` |
| k_(N−3)、v_(N−3) 多播 | 粉色 key 接入各 MAC，青色 value 从下方接入各累加单元 | `lanes()` 中的 multicast 组、`main_routes()` |
| 对各 head 执行 MAC | 粉色 MAC 框之后是蓝色乘积卡片，错位堆叠与上方括号表示 head 维度 | `stack()`、`LAYOUT["products"]` |
| 重缩放并更新分母与输出向量 | 黄色累加器通过点线引出内部图。橙色矩形存储最大值、分母和输出向量，灰色运算节点与反馈线说明更新顺序 | `accumulator_detail()`、`operator()` |
| 将输出向量除以分母并送出 | 四行结果汇入绿色输出区，经 Scalar Div 进入 Output FIFO | `main_routes()`、`output()` |

## 可迁移改造点 / Adaptation guide

- **换并行度或迭代步**　同步调整 `LAYOUT` 中的 `query`、`mac`、`products`、`rescale` 四组坐标及 `lanes()` 的下标，并在 `main_routes()` 对应调整分支和输出连线。
- **换融合算子**　在 `accumulator_detail()` 更新寄存状态、运算节点和有向连线。由 `LAYOUT["inset"]` 设置展开区尺寸。
- **换视觉规范**　在 `PALETTE` 调整数据与运算的角色色，在 `FONTS` 调整标签字体。迁移到独立插图时可省去 `page-edge` 组，该组仅复现原裁图最右缘的正文残片。

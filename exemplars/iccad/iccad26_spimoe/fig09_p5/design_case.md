# 异构 PIM 架构总览 · Heterogeneous PIM architecture overview

**来源**　《SPIMOE: Exploiting Hybrid Sparsity for Reasoning MoE Inference on Heterogeneous PIM Architectures》，ICCAD 2026，第 5 页，图 9。  
**图注**　“Figure 9: Overall architecture of SPIMOE.”  
**复现结果**　941 × 560 px，ink_iou = 0.9972，mae = 3.64。

## 适用原文场景 · When to use

当段落同时回答“哪类算子在哪块硬件上执行”和“两个子系统如何交换数据”时，可采用这种三栏图。SPIMOE 的 §3.3.1 将解码阶段的注意力与专家 FFN 分配给不同的 PIM 基底。左栏展开一个 SRAM 核的执行单元，中栏给出通信路径，右栏从 HBM 堆叠逐层展开到单个存储体的计算电路。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | 对应绘图结构 |
|---|---|---|
| Attention–FFN disaggregation | 两块浅色底板分别包围 SRAM-PIM 与 HBM-PIM，双向箭头连接中央 NoC | `LAYOUT["panels"]`、`interconnects` 组 |
| 32 个独立 SRAM 核承担解码注意力 | 展开一个核的内部结构，用 Buffer、Trans. Unit 及 V/K 箭头给出输入路径 | `sram()`、`attention-units` 组 |
| 矩阵向量乘、softmax、标量操作、Top-K 选择 | PIM 阵列下接乘法器与加法树，SIMD 内区分向量和标量单元，Reduce Unit 单独成块 | `grid()`、`multiply_lanes()`、`simd` 组 |
| Ring AllGather 通信 | 灰线和圆点画出 4 × 8 网格，蓝色箭头标出集合通信的方向 | `network()` 中的 `routes` |
| HBM 权重驻留与存储体内 GEMV | 权重经 TP 箭头映射到通道堆叠，每个示例 Bank Group 并列放置 BA 与 MAC | `hbm_stack()`、`bank_groups()` |
| 存储体内运算的数据路径 | 从 PU 引出虚线放大框，展示 MUX、乘法器、Adder Tree、结果与反馈线 | `bank_detail()`、`processing-unit-detail` 组 |

## 可迁移改造点 · Adaptation guide

- **替换执行单元**　在 `sram()` 中调整模块名称、位置及 K/V 数据流。修改 `grid()` 的行列数和 `multiply_lanes()` 的横坐标列表，可改变阵列与并行运算通道。
- **替换互连拓扑**　在 `LAYOUT` 中修改 `mesh_x`、`mesh_y`，同步调整 `network()` 中有向路径的起止节点索引。
- **改变存储层级**　`LAYOUT["banks"]` 的每项给出组框纵坐标、内部单元纵坐标和组编号。变更层级时，同步调整 `bank_groups()` 的缓冲区连线与省略号。
- **调整版面与字色**　`LAYOUT["canvas"]` 和 `panels` 控制画布与分区。移动分区时同步平移其内部绘图组和跨栏箭头。`PALETTE` 与 `FONTS` 统一控制填色、描边和字号。

# 宏观流水线与 PE 数据通路 / Macro-pipeline and PE datapath

**论文**　*ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA*，FCCM 2026，图 7。  
**原图图注**　“Figure 7: Fine-grained pipelined SSM architecture.”  
**复刻验证**　1058 × 852 px，ink IoU **0.9551**，MAE **4.30**（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当论文同时解释“计算如何拆成并发流水级”和“一个流水级怎样沿特定维度并行”时，可采用上下两层视图。本例上图展示状态更新、投影和输出生成，下图展开状态更新引擎。读者可以追踪同一通道的标量如何广播，以及不同状态对应的权重如何进入各自的 PE。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应 SVG 组 |
|---|---|---|
| 三个解耦且并发工作的流水级 | 蓝、绿、橙三块虚线区域标明级边界，跨区箭头给出数据依赖 | `stage-1`、`stage-2`、`stage-3` |
| 沿状态维度 N 按 N_B 分块 | 矩阵右缘的绿色分块和水平箭头对应同一组状态，N、D 标记两个维度 | `prior-state`、`transition-matrix`、`updated-state` |
| 同一通道 d 的标量供各 lane 共享 | 从 Δ 和 u 的向量中选取对应单元，在广播前计算乘积。浅蓝方块表示 Δ，浅绿方块表示 Δu | `broadcast-inputs` |
| 每条 lane 使用对应的 A、B 切片 | 上方两个存储块连接堆叠的 PE，正面展开一条 lane 并标出操作数下标 | `bram-A`、`bram-B`、`pe-lane-stack` |
| 离散化和递归状态更新 | 上支路计算 (Δu)B，下支路经乘法和指数近似得到衰减门。寄存器反馈与门值相乘，再与上支路结果相加 | `pe-lane-0` |
| 并行写回状态块 | 多个输出箭头指向矩阵，高亮列和尺寸标记给出写回位置与块形状 | `state-update` |

## 可迁移改造点 / Adaptation Guide

- **流水线划分**　用 `LAYOUT["stage_boxes"]` 调整各级范围，在 `macro()` 中同步修改级名、输入输出和跨级连线。
- **并行粒度**　用 `LAYOUT["lane_offsets"]` 控制示意中的堆叠层数，用 `grid()` 的行列数和高亮单元指定切片方向。实际并行度由标签 N_B 表示。
- **计算与广播**　在 `broadcast()` 中改写共享标量的生成过程，在 `micro()` 中通过 `route()`、`op()` 调整局部运算、寄存器和反馈路径。
- **视觉样式**　用 `PALETTE` 统一不同视图中的操作数颜色，用 `FONTS` 调整默认字体。`TYPE_STYLES` 保存本图特定标签的字宽与基线微调。

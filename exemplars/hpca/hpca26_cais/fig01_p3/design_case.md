# 从算子依赖到通信原语｜From operator dependencies to communication primitives

**原型**　体系结构动机图。先定位工作负载中的数据依赖，再把指令语义与执行时序并排对照。

**论文**　*Towards Compute-Aware In-Switch Computing for LLMs Tensor-Parallelism on Multi-GPU Systems*，HPCA 2026，图 1。

**原图注**

> Fig. 1: Motivation for Compute-Aware In-Switch Computing in Tensor Parallelism. (a–b) Tensor Parallelism (TP) in LLM. (c–f) Collective Communication and Computation Kernel Relationship. (g–i) Comparison of Existing NVLS Primitives, Compute- aware TP Requirements and Our Proposal. (j-k) Comparison of Computation Details between Existing NVLS and Our Proposal.

**复现指标**　2168 × 1515 px，ink_iou **0.9337**，RGB MAE **4.19**。剩余差异主要在小字号字形、虚线和曲线边缘。

## 适用原文场景｜When to use

当论文需要解释“单独加速通信后，计算为何仍需等待”时，可沿一个具体的数据块组织证据。本文选取 AllGather 后紧接 GEMM 的情形。现有 GPU 先将数据推送给其他 GPU，消费者须等全局屏障后才能加载。CAIS 让执行计算的线程块直接拉取远端数据，从而把依赖缩小到线程块内部。双栏时序图展示这一变化如何让通信和计算重叠。

## 原文语义 → 视觉元素映射表｜Text-to-visual mapping

| 原文概念 | 视觉编码 | 对应绘图入口 |
|---|---|---|
| Basic TP 使用 AllReduce，TP with SP 引入 AllGather 和 Reduce-Scatter | (a–b) 上下对齐 Transformer 阶段，保留残差支路；虚线框标出并行区间 | `pipeline()` |
| 集合操作在 GEMM 之前或之后，决定内核需要读入或写出数据 | (c–f) 两行分别显示两块 GPU 的矩阵分片；蓝色横向和斜向箭头区分本地与远端访问 | `matrix()`、`tile()` |
| AG-GEMM 需要读，而现有 AllGather 的 multimem.st 使用推送 | (g–h) 将 Push 与 Read Memory 沿同一连线配对，用红叉标记冲突 | `comparisons()` |
| ld.cais 对应 Pull，red.cais 对应 Push | (h–i) 绿色分支把四类内核需求连到两种原语，勾号标记匹配 | `comparisons()` |
| 全局屏障限制重叠，直接远端加载只需局部屏障 | (j–k) 左右并列伪代码和 GPU 数据路径；下方按 SM 与 NVLink 对齐时间条，跨行橙条表示全局等待 | `CODE`、`gpu_pair()`、`timeline()` |

## 可迁移改造点｜Adaptation guide

1. **换工作负载**　修改 `pipeline()` 中的阶段标签和连接，配套调整 `BOX_LAYOUT` 中的阶段框。保留两行相同阶段的横向位置，便于读者定位新增的集合操作。
2. **换分片与访问语义**　修改 `matrix()` 的 `cells`、分片方向和箭头端点，同时更新 `comparisons()` 的原语、模式和匹配关系。
3. **换执行机制**　同步修改 `CODE`、`gpu_pair()` 的传输方向，以及 `BOX_LAYOUT` 中两组时间条的起点和长度。本文时间轴表示先后、等待与重叠。若要表示实测时延，应补充单位和刻度。
4. **换版式**　从 `LAYOUT`、`BOX_LAYOUT`、`PALETTE` 和 `FONTS` 调整画布、几何、颜色和字体。`TYPE_METRICS` 保存原图标签的字形校准，新措辞使用基础样式。

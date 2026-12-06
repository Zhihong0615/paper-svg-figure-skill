# 双层流式加速器数据流图 · Streaming accelerator dataflow

**论文**　*ImageHD: Energy-Efficient On-Device Continual Learning of Visual Representations via Hyperdimensional Computing*，FCCM 2026，图 5。

**原图图注**　“Fig. 5. Compute Flow of our On-Device Continual Learning Accelerator”

**复刻指标**　1529 × 760 px，ink IoU = 0.9928，MAE = 3.10（8 位 RGB）。93.69% 的像素在三个颜色通道上的误差均不超过 15。

## 适用原文场景 · When to use

适合描述同一数据项如何穿过多级专用硬件，以及每一级何时读取或更新片上状态。本文从空间分块讲到重复的残差层，再讲特征如何编码成超向量并更新原型。上层用一条主线展开单个残差块，下层沿另一条主线展开学习过程。跨层的长箭头使两段仍可按数据流顺序阅读。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| 图像分块、特征图分行缓存、局部窗口读取 | 输入块与较深的行缓冲块使用相同的通道色，在后者前端用红色虚框标记窗口 | `tensor()`、`feature_stage()` |
| 扩展 PCU → DCU → 投影 PCU，逐层重复 L 次 | 白框内展开一次流水线，两端复用 PCU 图形。DCU 将四个权重 bank 分别连到对应的 DPE | `pcu()`、`dcu()` |
| stride = 1 时将暂存输入加回投影输出 | 顶部旁路跨过三个计算级，向下进入圆形加法节点 | `feature_stage()` |
| HEU 以 level 与 position 表做绑定和多数捆绑 | 两个彩色表从上下馈入编码器，内部依次画出 XOR、加法树与阈值符号，输出进入绿色 HV 缓冲区 | `learning_stage()`、`grid()` |
| HLU 对原型计算 Hamming 距离并更新原型 | XOR、加法树与 Arg Min 串联，上下反向箭头表示原型读取及写回 | `learner` 组、`prototype-memory` 组 |
| CMU 周期性合并原型以限制存储增长 | 右侧独立模块容纳 LFSR、Classifier、Adder 与 FIFO，双向箭头连接学习单元和原型存储 | `merger` 组、`fifo-memory` 组 |

## 可迁移改造点 · Adaptation guide

- 改流水级数时，调整 `feature_stage()` 中的级间连接与旁路终点。复用 `pcu()` 表示相同硬件，按需更新重复次数标签。
- 改缓存组织时，编辑 `LAYOUT` 中表格的左上角、宽高、列数、行数。通过 `grid()` 的 `columns` 参数选择按行或列着色；立体缓冲块的纵深由 `tensor()` 的 `depth` 控制。
- 替换学习算法时，修改 `learning_stage()` 内的 `op()` 序列和读写箭头。用 `PALETTE` 统一硬件、存储和数据通道颜色，用 `FONTS` 调整标签字体。

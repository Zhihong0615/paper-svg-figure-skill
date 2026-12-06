# 并行训练与流式推理 / Parallel training and streaming inference

**论文 / Source**　*HGQ-LUT: Fast LUT-Aware Training and Efficient Architectures for DNN Inference*, FCCM 2026, Fig. 4.

**原图图注 / Caption**　“Figure 4. The overall network architecture used for the CEPC gas detector PID task during training (left) and FPGA-based inference (right).”

**复现指标 / Fidelity**　1101 × 499 px · ink IoU **0.8834** · MAE **2.76** on the 0–255 channel scale.

## 适用原文场景 / When to use

当论文需要解释一个按窗口训练的模型如何在采集带宽受限的 FPGA 上逐拍执行时，可并排展示两种视图。左图沿水平方向展开窗口，读者可以看出一次预测依赖哪些邻窗。右图用移位寄存器和累加反馈说明相邻时间步之间需要保留哪些状态。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 论文语义 | 视觉编码 | Python / SVG 对应项 |
|---|---|---|
| 一条波形含 3000 个样本，每拍读 20 个，共 150 窗 | 左侧并排的 `[20]` 框与省略号表示重复窗口，右侧入口标出每拍输入形状 | `training()`、`tensor()`、`shift-register` |
| 常规卷积将每窗投影至 8 个特征；一次预测使用 60 个输入样本 | 左侧相邻三个 `[8]` 节点汇入同一 `[16]` 节点，右侧三个寄存器保留同样的上下文 | `patch-neighborhoods`、`LAYOUT["registers"]` |
| LUT 层得到每窗预测 | 两侧均沿竖直方向排列 `[16] → [16] → [1]`，对应逐窗标量输出 | `training_rows`、`inference-layers` |
| 时间步决定窗口权重，加权后累加总计数 | 训练图逐列画乘法。硬件图以计数器驱动查表，将权重送入乘法器，再送入带复位和反馈的加法器 | `multiply()`、`time-dependent-weight`、`output-accumulator` |
| 150 拍采集加 1 拍同步 | 两侧输出分别标为长度 150 的向量和每 151 拍一个标量 | `training()`、`inference()` 的输出标签 |

## 可迁移改造点 / Adaptation guide

- **窗口与层级**　改 `LAYOUT["windows"]` 调整展示列的位置，在 `training()` 中同步修改邻接关系、层宽和箭头端点。特征框尺寸由 `feature_width` 与 `feature_height` 控制。
- **硬件状态**　按所需历史窗口数修改 `registers` 及 `inference()` 中的汇聚连线。由新任务的窗口数和同步开销重新计算输出周期。
- **排版**　`PALETTE`、`FONTS` 提供基础样式，`TYPESET` 保存原图文字的字距微调。新标签直接调用 `label()` 即可使用常规字距。

# 双向编码器与递推数据流展开图 · Encoder architecture with a dataflow inset

**论文来源**　*ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA*，FCCM 2026，Figure 1。

**原图图注**　“Figure 1: Architecture of the ViM encoder and the detailed dataflow of the selective SSM mechanism.”

**复刻验证**　1054 × 677 px，ink IoU **0.9662**，MAE **3.76**（RGB 通道取值 0–255）。

## 适用原文场景 · When to use

当段落既指出主要计算负载，又解释其中一个模块如何依赖输入更新状态时，可以采用这种布局。本文指出，ViM 编码器的计算主要集中在不同维度的稠密线性投影和承担内容感知门控的 selective SSM。左图让读者找到这些运算在两条扫描路径中的位置，右图让读者沿箭头追踪一次状态更新。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文或图注中的概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| ViM encoder architecture | 在同一外框内并排放置前向、后向 SSM，以 Flip 方块标记序列反转，以底部加法节点表示汇合 | `encoder()`、`branch()` |
| Dense linear projections of varying dimensions | 重复使用浅蓝梯形，宽口与窄口提示维度变换方向；图例给出统一符号 | `projection()`、`legend()` |
| Selective SSM as a content-aware gate | 左侧列出 Δ、B、u、C 与门控输入 z，右侧把 z 连至输出端的逐元素乘法 | `branch()`、`selective_ssm()` |
| Detailed dataflow of the selective SSM | 虚线引出局部展开图，桃色框圈出状态更新回路；箭头从加法节点返回乘法节点，使递推关系可追踪 | `selective_ssm()`、`wire()`、`operator()` |

## 可迁移改造点 · Adaptation guide

- **调整版面**。编辑 `LAYOUT` 的画布、三个面板边界和 `branch_origins`。改变分支间距时，同步移动 `encoder()` 中跨分支连线的端点。
- **更换计算模块**。在 `branch()` 修改共享的投影、参数和标签，两条路径会同步更新。在 `selective_ssm()` 中按新方程修改输入名、运算节点和有向连线，并在 `legend()` 中同步更新符号。
- **统一视觉样式**。用 `PALETTE` 调整运算类别颜色，用 `FONTS` 与 `label()` 调整字体及标签宽度。若新论文给出确切的投影维度，可在梯形旁添加输入、输出维度。

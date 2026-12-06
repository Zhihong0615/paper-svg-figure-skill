# 解码注意力双阶段数据通路 · Two-stage decoding attention

**论文 / Source**　TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs，FPGA ’26。

**原图题注 / Caption**　“Figure 8: Detailed Design of Decoding Attention”

**复现指标 / Fidelity**　1137 × 431 px，ink_iou = 0.9727，mae = 2.77（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当论文解释单个 token 的查询如何依次使用两组片外缓存，并在片上完成分数归一化时，可采用此构图。两条自上而下的 AXI 通路标明每个计算阶段读取哪组缓存；沿水平方向追踪数据，则能看出中间分数在哪里暂存、在线统计量在哪里汇入后续计算。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图入口 |
| --- | --- | --- |
| 单 token 的 Q 预载到片上，再按头参与计算 | 左侧地址端口 → Query → 竖排 Head 1、Head 2；浅绿与浅橙沿后续阶段复用 | `input_stage()`、`head_row()` |
| K、V 从片外 DDR 经 AXI 读取 | 粉色 K Cache 与青色 V Cache 各有一支向下的宽箭头，分别指向分头数据 | `cache()` |
| 将 QKᵀ 与 V 的加权聚合解耦 | 两个珊瑚色 Head-wise MAC 分别接收 K 和 V；右端 MAC 向下写出分头结果 | `mac()`、`connections()`、`decoded-output` 组 |
| 在线 softmax 与分数计算部分融合 | 第一段 MAC 下方分支更新 max 和 Σ；虚线框标明运算范围，遍历一个 token 后支路汇入主线 | `online_softmax()`、`connections()` |
| 中间注意力分数保留在片上 | 两段 MAC 之间的蓝色四格缓冲区标记为 Atten. Score Stream，读出路径标记为 Projection | `score_buffers()` |

## 可迁移改造点 / Adaptation Guide

- 调整 `LAYOUT` 中的缓存宽度、计算单元位置和缓冲区起点，再在 `connections()` 中对齐相关箭头端点。
- 改变头数时，同步修改 `head_row()` 的分段与标签，以及 `score_buffers()` 中对应的分头色块。蓝色流缓冲区的格数由独立循环控制。
- 替换在线统计量时，在 `online_softmax()` 更新算子、标签和分支范围。颜色与字体分别由 `PALETTE`、`FONTS` 控制。
- 新图可省去 `crop_margins()` 调用。该组专门保留本次论文截图边缘的残字。

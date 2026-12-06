# 双阶段推理与算子展开 · Two-phase inference with operator detail

**论文来源 / Source** — *TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs*, FPGA ’26, Fig. 1.

**原图图注 / Caption** — “Figure 1: Breakdown of TeLLMe 1.58-bit Model Inference Process with Prefill and Generation”

**复刻验证 / Fidelity** — 1060 × 607 px，ink IoU **0.9816**，MAE **4.39**（RGB 通道范围 0–255）。

## 适用原文场景 / When to Use

当段落同时讨论模型的执行顺序、阶段间状态复用及算子到硬件单元的分配时，可采用此图式。TeLLMe 的 prefill 和 decode 都执行 embedding、重复的 decoder block 与 LM head。读者先沿中央两列追踪一个 token 如何触发下一步生成，再沿虚线到两侧比较 KV cache 的写入与读取。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应绘图结构 |
|---|---|---|
| Prefill 使用 GEMM，decode 使用 GEMV | 中央并列两条纵向路径。首个输出 “to” 通过折线进入 decode，随后生成 “Happy” | `prefill_pipeline`、`decode_pipeline`、`token`、`arrow` |
| Decoder block 重复执行，首 token 和后续 token 对应不同延迟 | 方框旁标 ×N，两列下方保留原图的 TTFT 与 TOPT | 两个 pipeline 中的 `cross`、双向箭头及标签 |
| Prefill 写入 KV，decode 加载缓存值参与注意力计算 | 两个 MHA 面板保留 K/Q/V 投影次序。浅橙色缓存圆柱表示写入，浅绿色表示读取 | `prefill_attention`、`decode_attention`、`cache` |
| 量化、投影、反量化与 RoPE 构成注意力输入路径 | 黄色量化框分叉至蓝色投影框，再接紫色反量化框。K、Q 分支额外经过梯形 RoPE | `STYLES`、`box`、`rope` |
| SwiGLU 合并 gate 与 up 两路，残差加法位于 RMSNorm 之前 | 右侧 FFN 中 gate 分支经 SILU 后接乘号，长旁路线在归一化前汇入加号 | `feed_forward`、`gate_product`、`operator` |
| 软件算子分配给不同硬件单元 | 彩色虚线框跨越多个算子，底部图例标明 TLMM-FUSE、RPA、DA、RMS-MAX 的颜色 | `enclosure`、`engine_legend`、`PALETTE` |

## 可迁移改造点 / Adaptation Guide

- **更换推理阶段。** 修改两个 pipeline 函数中的输入词、输出词、重复次数及阶段名称，并按新模型调整阶段间 token 连线的端点。
- **更换算子。** 在对应的 attention 或 FFN 函数中调整节点与连线。调用 `cache` 时用 `write` 或 `read` 指定缓存状态，用 `operator` 选择加法或乘法。
- **更换硬件划分。** 调整 `enclosure` 的范围与引擎颜色键，并同步更新 `engine_legend`。算子填色由 `STYLES` 单独管理。
- **调整版面。** `LAYOUT` 控制画布、标题裁切、箭头及虚线规格。各面板函数使用像素坐标，`FONTS` 和 `label` 控制字体与基线排版。

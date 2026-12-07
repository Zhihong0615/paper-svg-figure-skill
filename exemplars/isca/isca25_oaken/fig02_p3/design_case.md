# 从自回归解码到批处理注意力 · From decoding to batched attention

**图式**　流程总览 → 层内展开 → 逐请求矩阵运算。  
**论文**　*Oaken: Fast and Efficient LLM Serving with Online-Offline Hybrid KV Cache Quantization*，ISCA 2025，Figure 2。

**原图图注**

> Figure 2: (a) Structure of LLM inference and decoder layer during the prefill and generation phases. (b) Operations in the multi-head attention layer, including activation-weight and activation-activation operations, during the generation phase of batched inference for three requests.

**复现指标**　2138 × 600 px，ink_iou = 0.9771，mae = 3.69，94.08% 的像素在各颜色通道上的误差均不超过 15。

## 适用原文场景 · When to use

当论文先描述多步推理，再解释其中某个算子为何受访存限制时，可沿着同一条数据依赖逐级放大。本文的三个请求可以复用投影权重，而每个请求都需要读取自己的 K、V。图中权重只画一次，K、V 则按请求分别画出，让读者能直接从操作数判断复用发生在哪里。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文语义 | 视觉编码 | 绘图入口 |
|---|---|---|
| Prefill 一次处理提示词，generation 每步生成一个 token | 左侧词卡堆进入 decoder，底部蓝色输出词卡沿折线回到下一步输入；竖虚线划分阶段 | `inference()`、`stack()` |
| 多头注意力位于重复的 decoder 层中 | 虚线展开一层，保留残差支路；深色 Multi-Head Attention 框连接第二级展开 | `decoder_detail()` |
| 生成阶段保存 K、V，后续注意力计算读取缓存 | 顶部蓝色 KV Cache 横条；红色上箭头表示写入，下箭头落到对应乘法的输入线上 | `flow()` |
| Generate QKV 和 Projection 跨请求共享权重 | 每个灰色权重矩阵仅出现一次；三格向量表示三个请求，红色 Shared 标明复用关系 | `vector()`、`qkv-linear-transform` 和 `output-projection` 分组 |
| 每个请求有自己的 K、V，需要独立读取 | 三行保留下标 1–3，各自完成 Softmax(Qᵢ × Kᵢᵀ) 和 Sᵢ × Vᵢ；两列矩阵下方标注 Not Shared | `batched_ops()` 中的 `request-1` 至 `request-3` 分组 |

## 可迁移改造点 · Adaptation guide

- 替换解码示例时，修改 `PROMPT_WORDS` 和 `GENERATED_WORDS`。用 `LAYOUT["decoder_x"]` 调整各时间步的位置，并同步移动回接箭头的折点。
- 改写网络结构时，编辑 `decoder_detail()` 的 `stages` 以及对应残差支路的起止点。用 `flow()` 配置算子和缓存读写方向。
- 改变批量大小时，同步调整 `LAYOUT["request_rows"]`、`Q_COLORS`、`E_COLORS` 及 `batched_ops()` 中逐行的矩阵坐标和填色。共享权重仍在请求循环外绘制。
- 用 `PALETTE` 统一替换语义配色。新增文字默认使用 `FONTS`，需要对齐既有版式时可通过 `TYPE_METRICS` 微调字宽与基线。

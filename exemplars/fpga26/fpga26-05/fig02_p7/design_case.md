# 倍增预测跨度的多负载折线图 · Accuracy across doubling horizons

**出处 / Source**　*CXL-SpecKV: A Disaggregated FPGA Speculative KV-Cache for Datacenter LLM Serving*，FPGA ’26，§4.3.1，p. 7，Figure 2。

**图注 / Caption**　“Figure 2: Token prediction accuracy vs. prediction horizon 𝑘 for different workloads. Top-4 accuracy exceeds 95% for most workloads.”

**复现指标 / Fidelity**　1017 × 633 px，ink_iou = 0.9494，mae = 0.64。

## 适用原文场景 / When to use

当实验段落需要同时回答“预测得越远，准确率如何变化”和“哪些负载受影响更大”时，可用同一坐标系比较各负载的测量序列。本图中，从跨度 8 增至 16 时，代码生成的准确率从约 87% 降至 78%，降幅大于其余三组。

## 原文语义 → 视觉元素映射 / Text-to-visual mapping

| 原文概念 | 视觉编码 | 绘图实现 |
|---|---|---|
| LSTM 预取器的预测跨度 | 横轴按 1、2、4、8、16 等距排列，每一步表示跨度翻倍 | `HORIZONS` 与 `xs` |
| Token prediction accuracy | 纵轴以百分比表示，显示 75–100%，网格间隔 5 个百分点 | `Y_LABEL`、`LAYOUT["range"]`、`y_at` |
| 四种工作负载 | Chatbot 用蓝圆，Summarization 用橙方块，Code Generation 用绿三角，QA 用红菱形 | `SERIES`、`PALETTE`、`marker` 与左下图例 |
| 各跨度下的观测和变化 | 标记定位单次观测，折线连接同一负载的相邻跨度；95% 网格线可读出相对阈值的位置 | 每个工作负载组内的标记和 `polyline` |

## 可迁移改造点 / Adaptation guide

用新实验的实测百分比替换 `SERIES` 中按跨度排列的数列。本复本的数值由原图几何位置估算。改变预测跨度时同步更新 `HORIZONS` 和每组观测；若新横轴要求按数值距离定位，修改 `xs` 的计算。通过 `TITLE`、`X_LABEL`、`Y_LABEL` 指明任务与单位，通过 `LAYOUT` 调整量程、网格步长和图例空间；配色和字号分别集中在 `PALETTE` 与 `FONTS`。

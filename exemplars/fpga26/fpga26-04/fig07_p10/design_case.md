# 多模型强化学习曲线 · Multi-model RL learning curves

**论文来源**　Duc Hoang, Aarush Gupta, and Philip Harris, *KANELÉ: Kolmogorov-Arnold Networks for Efficient LUT-based Evaluation*, FPGA ’26, Figure 7.

**Original caption**

> Figure 7: PPO training on HalfCheetah-v5 with 5 seeds. The quantized KAN actor (8-bit) outperforms both the KAN (FP) and the larger MLP (FP), despite using ∼5× fewer parameters, showing robustness to quantization and strong parameter efficiency.

**复现指标**　990 × 656 px，ink IoU **0.9782**，MAE **1.00**（RGB 通道范围 0–255）。

## 适用原文场景 · When to use

当论文需要同时说明“训练过程中何时拉开差距”和“相同步数下最终获得多少回报”时，可采用此图型。本例中，两类 KAN 的曲线随训练逐渐高于 MLP，最终 8-bit KAN 获得 2762.2 的回报。若段落同时讨论参数效率，可在图例标出网络维度，并在图注中给出参数量比较。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | 源码位置 |
|---|---|---|
| 在 HalfCheetah-v5 上运行 PPO | 标题标识任务，横轴为训练步数，纵轴为 episode reward | `TITLE`、`axes()` |
| 比较架构和精度 | 蓝、橙分别表示 MLP FP、MLP 8-bit，绿、红分别表示 KAN FP、KAN 8-bit | `SERIES`、`PALETTE`、`curves()` |
| 五个随机种子下的训练表现 | 实线给出汇总轨迹，同色浅带表示原图中的波动范围。所给图注未指定带宽的统计定义 | `SAMPLES` 的 `mean`、`lower`、`upper` |
| 量化 KAN 的最终回报最高 | 图框右侧用同色数值标出终值，并错开相邻的 MLP 标签 | `SERIES` 中的终值与标签偏移 |
| KAN 约用五分之一的参数 | 图例列出 KAN [17, 6] 和 MLP [17, 64, 64, 6] 的结构，参数量比例由图注说明 | `legend()`、`SERIES` |

## 可迁移改造点 · Adaptation guide

1. 用新实验的任务名和模型配置更新 `TITLE`、`SERIES` 与 `PALETTE`。每个系列的键关联曲线、色带、图例和终值标签。
2. 替换 `SAMPLES`。中心曲线使用“千步数,回报”坐标对，上下界为等间隔采样的回报序列。通过 `LAYOUT["band_start"]` 和 `LAYOUT["band_step"]` 指定色带的采样位置，并在新图注中说明种子数和带宽定义。
3. 在 `LAYOUT` 中调整坐标范围、刻度、图框和图例位置。若终值接近，调整 `SERIES` 每项的最后一个值，仅移动终值文字。用 `FONTS` 统一调整字号。

# 双轴并列柱状图 · Throughput and latency across sequence configurations

**论文来源 / Source**　TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs，FPGA ’26，第 9 页。

**原图题注 / Caption**　Figure 10: TeLLMe LLM Inference Performance

**复现指标 / Fidelity**　1026 × 566 px，ink_iou = 0.9611，mae = 1.50。

## 适用原文场景 / When to use

当实验段落同时讨论输入长度、输出长度对预填充延迟和解码吞吐量的影响时，可将每种配置画成一对柱。按输入长度分组，再按输出长度排序，读者就能观察控制一个变量后的变化。例如，提示长度固定为 128 时，生成长度从 128 增至 512，预填充时间维持在 0.96 s，解码吞吐量从 23.3 降至 17.6 tokens/s。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 十种提示长度与生成长度组合 | 每组共用一个倾斜的 `[prompt,gen]` 标签，两个数均以 token 计 | `DATA` 前两列、`draw_series()` |
| 解码速率最高约为 25 tokens/s | 组内右侧绿柱对应左侧绿色刻度，首组柱顶标出 24.6 | `decode`、`ordinate()`、`decode_axis` |
| 预填充等待时间随提示长度增加 | 组内左侧蓝柱对应右侧蓝色秒刻度，同一提示长度的蓝柱等高 | `prefill`、`SCALES`、`prefill_axis` |
| 短提示配置兼具较高吞吐量与较低延迟 | 前四组柱顶可分别读出 17.6–24.6 tokens/s 与 0.45–0.96 s；比较同一指标时沿同色柱横向阅读 | `draw_series()` 中的数值标签、`draw_legend()` |

## 可迁移改造点 / Adaptation guide

- 在 `DATA` 中逐行替换提示长度、生成长度、吞吐量和预填充时间。保留相同提示长度的连续排列，便于比较输出长度的影响。
- 在 `SCALES` 设置两轴上限，在 `draw_axes()` 设置刻度间隔与单位，并同步调整 `draw_series()` 的网格间隔和数值精度。
- 用 `LABELS` 修改指标名称，用 `PALETTE` 保持柱色与轴色对应。类别数量改变时，调整 `LAYOUT` 的首组位置、组距和柱宽。较长标签可配合 `FONTS` 和图例间距调整。

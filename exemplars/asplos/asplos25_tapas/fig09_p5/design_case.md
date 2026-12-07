# 总体分布与槽位差异 ｜ Fleet CDF and per-slot quartiles

**Paper** — *TAPAS: Thermal- and Power-Aware Scheduling for LLM Inference in Cloud Platforms*, ASPLOS 2025, Figure 9, p. 5.

**Caption** — “Figure 9. Distribution of temperatures for over 3,000 GPUs and their memory at high load with comparable inlet temperatures in a single data center.”

**复刻精度** — 1042 × 403 px，ink_iou = 0.9657，mae = 1.74。曲线与四分位数均依据图像估读。

## 适用原文场景 (When to Use)

当论文先报告“相近工况下，设备温度仍相差超过 20 °C”，随后讨论“差异与服务器内的位置有关”时，可用这一双面板结构。左图在同一累计比例下比较 GPU 与显存的温度，右图按物理槽位展开，读者能同时检查典型温度与组内离散程度。

## 原文语义 → 视觉元素映射表 (Text-to-Visual Mapping)

| 原文概念 | 视觉编码 | Python 对应项 |
|---|---|---|
| 同一机房、相近进风温度、高负载下的 3,000 多块 GPU | 左图横轴为温度，纵轴为累计占比。曲线跨越的温度范围体现总体差异 | `TEMPERATURES`、`CDF` |
| 显存通常比 GPU 温度低 | 同一累计占比下，橙色显存曲线偏左。两图沿用同一组颜色 | `PALETTE`、`legend()` |
| 单台服务器有 8 个 GPU 槽位，偶数槽更靠近进风口 | 右图保留 GPU1–GPU8 的物理顺序，偶数槽较低的柱顶显示位置差异；进风口位置由正文解释 | `SLOTS`、`LAYOUT["slot_pitch"]` |
| 各槽位的中位数及四分位距 | 每组两根柱的柱顶表示中位数，黑色须线两端表示 Q1 和 Q3；纵轴由 40 °C 起 | `SLOTS` 中的 `(q1, median, q3)` |
 
## 可迁移改造点 (Adaptation Guide)

- 换测量指标时，用新阈值替换 `TEMPERATURES`，在 `CDF` 填入对应的累计百分比，并在 `build()` 和 `axes()` 更新量程、刻度和单位。
- 换设备布局时，按实际物理顺序填写 `SLOTS`。用 `LAYOUT` 的 `first_slot`、`slot_pitch` 和 `bar_width` 调整首组位置、组距和柱宽。
- 更换比较对象时，同步修改 `CDF`、`SLOTS`、`PALETTE` 的系列名称与配色，并更新槽位标签。字体与字号由 `FONTS` 控制。

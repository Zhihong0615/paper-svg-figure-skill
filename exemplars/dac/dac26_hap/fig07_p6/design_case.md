# 分组阈值柱与匹配率折线 / Grouped utilization levels with match-rate curves

**论文来源 / Source**　*HAP: Efficient Quantization Harnessing Adaptive Precision for DNN Hardware Acceleration*, DAC 2026, p. 6.

**原图图注 / Caption**　“Figure 7: Match rate and PE utilization based on ViT-B.”

**复刻验证 / Fidelity**　996 × 322 px，ink_iou = 0.9781，mae = 1.66。除正文列出的数值外，复刻数据按图中柱顶和标记中心估读。

## 适用原文场景 / When to Use

适用于双参数扫描，尤其是某种放宽条件能提高匹配率、却降低匹配样本利用率的情形。HAP 固定每组的 R，再从左向右增大 ws_max。读者可以在同一组中看到匹配率上升、黄色柱顶下降、蓝色柱顶趋稳，从而理解为何作者在 R = 8、ws_max = 3 时选定整体 PE 利用率已达 91.0% 的配置。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文语义 | 图中读法 | Python / SVG |
|---|---|---|
| 改变 R 与 ws_max | 横轴四组对应 R = 2、4、8、16。组内编号 1–4 由第二行图例解释 | `SERIES`、`WS_MAX`、`legend()` |
| 无重排时 PE 利用率约 66.8% | 灰柱上沿给出各配置共有的参照值，左轴从 50% 起 | `NAIVE`、`util_y()` |
| Overall 与 Match 衡量不同样本范围的利用率 | 蓝色上沿读整体利用率，黄色上沿读匹配样本利用率。两者均为左轴上的绝对百分比 | `SERIES` 中的 `overall`、`matched`，SVG 组 `utilization-bars` |
| 放宽匹配条件后更多样本可匹配 | 珊瑚色三角形依右轴读取，只连接同一 R 下的四个配置 | `rate_y()`、`rate_curve()` |
| 选定配置接近饱和 | R = 8 组第三根蓝色上沿为 91.0%，第四根仅略高 | `SERIES` 中 R = 8 的 `overall` |

## 可迁移改造点 / Adaptation Guide

- 用新实验的外层参数与三组配对测量替换 `SERIES`，同步更新 `WS_MAX`、`NAIVE` 和图例文字。保留分层柱时，每个配置应满足基准值 ≤ 整体值 ≤ 匹配样本值。
- 更换坐标范围时，同时修改 `util_y()`、`rate_y()` 和 `draw()` 中两轴的刻度序列。水平网格对准折线所用的右轴。
- 在 `LAYOUT` 中配置画布、柱宽、柱间距和组间距。若组内配置数改变，调整 `legend()` 第二行的编号布局。`PALETTE` 和 `FONTS` 控制配色与字体。

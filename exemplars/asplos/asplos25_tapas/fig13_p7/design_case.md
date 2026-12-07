# 同时间窗双面板时序图 · Paired time-series panels

**来源 / Source** — *TAPAS: Thermal- and Power-Aware Scheduling for LLM Inference in Cloud Platforms*, ASPLOS 2025, Figure 13.

> Figure 13. Normalized load over time for an example VM and power over time for an example row.

**复现质量 / Fidelity** — 1049 × 469 px，ink_iou = 0.9219，mae = 2.44。

## 适用原文场景 / When to Use

当段落需要比较同一观测窗口内两个系统层级的波动幅度和节律时，可采用并排时序图。本例中，单台 VM 的负载反复从低谷升至尖峰，而示例机架行的功率在较窄的高位区间内起伏。读者可以沿相同的周刻度比较两条曲线。这一解读来自图注和图形；所给上下文没有额外引用段落。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 图注概念 | 视觉编码 | Python / SVG 对应 |
|---|---|---|
| “example VM” 的负载 | 左图单条蓝线呈现负载尖峰、持续时间及峰间低谷 | `SAMPLES["vm-load"]` → `vm-load-series` |
| “example row” 的功率 | 右图沿用蓝线，以独立纵轴标题标明功率 | `SAMPLES["row-power"]` → `row-power-series` |
| “over time” | 两图等宽，每 7 天一个主刻度，横跨 28 天 | `LAYOUT["xlim"]`、`LAYOUT["days"]` |
| 归一化读数 | 两图使用相同纵轴范围，点划网格每隔 0.25 对齐 | `LAYOUT["ylim"]`、`LAYOUT["levels"]` |

## 可迁移改造点 / Adaptation Guide

- **替换数据** — 在 `SAMPLES` 中填入“采样序号:归一化数值”对，在 `PANELS` 中设置相应的每日采样数。两个面板可使用不同采样频率，`draw_panel()` 会将序号统一换算为天。
- **调整窗口和标尺** — 修改 `LAYOUT` 的轴范围与刻度。比较波动幅度时，两图应保留相同的归一化纵轴范围。
- **更换指标与版式** — 在 `PANELS` 更换纵轴名称及分图题，在 `LAYOUT` 调整面板宽度和间距，在 `PALETTE`、`FONTS` 调整配色和字体。图题长度变化时，在 `draw_panel()` 末尾调整其横向位置。

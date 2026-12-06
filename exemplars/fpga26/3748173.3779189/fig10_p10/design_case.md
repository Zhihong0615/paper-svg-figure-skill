# 分阶段硬件吞吐量对比 · Phase-specific throughput comparison

**论文来源 / Source** — Jindong Li 等，*Hummingbird+: Advancing FPGA-based LLM Deployment from Research Prototype to Edge Product*，FPGA ’26，§6.4.1，Figure 10。

**原图注 / Caption** — “Figure 10: Decode and prefill speed comparision with commercial CPU and embedded GPU.”

**复刻指标 / Fidelity** — 2142 × 351 px，ink_iou = 0.9084，mae = 1.77。柱高和理想曲线的数据由原图坐标反推，属于近似值。

## 适用原文场景 / When to Use

适合论证“平台间的吞吐量差距随推理阶段和序列长度而变化”。原文在解码实验中将预填充长度固定为 32，逐步增加输出长度。同组柱可检验两款 FPGA 相对 CPU 的速度优势，沿横轴追踪两根蓝柱则可观察长上下文中 XCZU2CG 与 XCZU3EG 的差距。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 读图方式 |
|---|---|---|
| Decode 与 prefill 吞吐量 | 左右面板分别绘制，均以 token/s 为单位 | 左图按线性刻度读绝对差值，右图按对数刻度读倍率 |
| 输出长度 32–16384；预填充长度 32–512 | 每翻倍一次，横轴前进一个等距柱组 | 沿同色柱追踪长度效应 |
| 商用 CPU、两款 FPGA 和嵌入式 GPU | 每组从左至右为珊瑚色 CPU、深蓝 XCZU2CG、浅蓝 XCZU3EG、青绿 Jetson AGX Orin | 两面板共用平台颜色及顺序 |
| 两款 FPGA 的理想解码速度 | 带加号和星号的灰色虚线，标记对齐相应 FPGA 柱中心 | 比较同平台柱顶与理想参考线的距离 |

## 可迁移改造点 / Adaptation Guide

- 用新实验的实测吞吐量替换 `DATA`，按 `HARDWARE` 的顺序组织每个平台的数据。同步调整 `PALETTE` 与图例名称。
- 在 `chart()` 中修改长度标签（本图为 `32 * 2**i`）及纵轴刻度，用 `y_coordinate()` 设置各阶段的单位比例和对数轴下界。
- 在 `LAYOUT` 中按组数分配面板宽度、组间距和柱宽。若有理论基准，用 `IDEAL` 存放与各组对应的参考值。

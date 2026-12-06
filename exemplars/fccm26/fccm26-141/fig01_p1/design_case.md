# 分阶段延迟对比图 · Stage-by-stage latency comparison

**论文 / Source**　*Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration*, FCCM 2026, Fig. 1.

**原图注 / Caption**

> Fig. 1. Latency comparison for both software and hardware implementation of the literature solution, compared to the respective pyramidal versions. Notably, the hardware does not benefit from the pyramidal as the software version does.

**复现指标 / Fidelity**　1073 × 491 px，ink_iou = 0.9611，mae = 2.95（RGB 通道范围 0–255）。

## 适用原文场景 / When to Use

当论文需要解释“同一种算法优化为何在两类平台上产生相反结果”时，可将每个平台的基线与优化方案相邻排列。本例中，金字塔配准将软件耗时从 2247 s 缩短至 1168 s；已有硬件方案却需要为每一级加载位流，重复的重配置开销使多级配准更慢。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念或图中证据 | 视觉编码 | 对应源码 |
|---|---|---|
| 软件采用由粗到细的配准后接近两倍速 | 前两行共用起点，橙条缩短，条内分别标注 2247s 和 1168s | `ROWS` 前两项、`TIMES` |
| 单分辨率硬件基线 | 第三行依次绘制红、蓝、橙三段，末段内保留 8.5s 标注 | `hardware` |
| 各金字塔层需要不同位流 | 第四行重复三组加载、传输、执行阶段；三个宽红段解释总条为何变长 | `hardware-pyramid` |
| 本文方案的阶段安排 | 第五行只出现一次红段，随后是三组蓝、橙段，便于逐段对照上一行 | `this-work` |
| 阶段在各平台间的含义一致 | 底部图例把红、蓝、橙分别关联到位流加载、数据传输和执行 | `PALETTE`、`LEGEND` |

## 可迁移改造点 / Adaptation Guide

- 在 `ROWS` 中修改方案顺序、阶段序列、各段右端点及标签位置。原图按示意宽度复刻；新图若需按秒比较，应由各阶段实测时长按统一比例计算累积端点。
- 在 `TIMES` 中填写有数据支持的时间标注。原图末两行只展示阶段与相对长度，未标注秒数。
- 用 `PALETTE` 和 `LEGEND` 同步修改颜色及阶段名称。用 `LAYOUT` 调整画布、条高、描边和图例，用 `FONTS` 调整字体。新标签默认按字体自身字距排版。

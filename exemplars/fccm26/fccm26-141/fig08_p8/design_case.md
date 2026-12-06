# 跨平台端到端延迟对比 · Log-scale latency comparison

**论文**　*Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration*, FCCM 2026, Fig. 8, p. 8.

**图注**　“Latency comparison against literature. PeterPan onlyPyr outperforms any other solution, with further gains attained using the DPPU (PeterPan₂).”

**复现指标**　1072 × 617 px，ink_iou = 0.9471，mae = 3.44。

## 适用原文场景 · When to use

当实验段落在同一任务、同一计时边界下比较多种硬件实现，而且耗时横跨数个数量级时，可用对数柱图同时交代绝对延迟与相对加速比。本例把同一 VCK5000 上的四种配置并列，让读者既能比较硬件平台，也能看到重配置开销和 DPPU 带来的差异。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念或主张 | 图中编码与读法 | Python 入口 |
|---|---|---|
| 完整 3D 配准，计时包括数据传输 | 共用任务标签；纵轴为秒，等距离主刻度表示耗时相差十倍。柱顶越低，完成任务越快。 | `axes()`、`latency_y()` |
| 文献方案包含不同算法和硬件，同一 Athena 有四种 GPU 配置 | 每根柱对应一个实现；两行图例分别标明算法与硬件，填色与纹理连接图例和柱。 | `SERIES`、`PALETTE`、`textured_box()` |
| PeterPan₂ 耗时 1.963 s，相对最快 GPU（A100）加速 6.93× | 末柱直接标秒数。A100 柱顶的 6.93× 表示 A100 耗时除以 1.963 s，其余倍率同理。 | `REFERENCE_SECONDS`、`Series.ratio` |
| TRILLI 的逐层重配置抵消了金字塔收益；完整 PeterPan 进一步缩短耗时 | 末四柱依次为 TRILLI、TRILLI_PYR、PeterPan-onlyPyr 和 PeterPan₂。10.15 / 3.06 ≈ 3.32，与正文基于原始数据报告的 3.31× 相符；onlyPyr 的 2.02× 直接给出加入 DPPU 后的加速比。 | `SERIES` 末四项 |
 
## 可迁移改造点 · Adaptation guide

1. 先确定任务与计时范围，再设置参考耗时 `REFERENCE_SECONDS`。将各方案的“耗时 / 参考耗时”写入 `SERIES`，由 `latency_y()` 把秒数映射到对数坐标。本图用印刷标注的舍入倍率重建柱高。
2. 用 `PALETTE` 和 `Series.texture` 指定各方案的填色和纹理。在 `LAYOUT` 调整柱宽、间距、每十倍耗时的像素距离和图例列距，在 `FONTS` 调整字号。
3. 替换 `axes()` 的任务名和单位。为独立发表的新图移除 `preceding-page-line` 上一段正文残片；此组仅用于复现给定截图的裁切边界。

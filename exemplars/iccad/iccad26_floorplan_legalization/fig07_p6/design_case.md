# 分阶段与端到端耗时对照 / Stage and end-to-end runtime comparison

**出处**　*Quality-Preserving Legalization for Analytical Floorplanning*，ICCAD 2026，Figure 7。

**Caption**　“Figure 7: Runtime comparison. (a) Legalization only (OpenROAD). (b) End-to-end (OpenROAD); both our legalization method and TritonMP SA method contain the runtime of RePlAce (hatched area). (c) End-to-end (Cadence): resources are shown in the legend.”

**复现指标**　1155 × 1004 px，ink_iou = 0.9434，mae = 2.27（RGB 通道取值 0–255）。

## 适用原文场景 / When to use

当实验段落同时报告单个算法阶段和整条流程的耗时时，可用相邻面板保留两种计时口径。本文在同一组 OpenROAD 设计上分别展示合法化耗时与端到端耗时，读者可以先看大设计上 Greedy 的增长，再判断共享前置步骤对总耗时的影响。Cadence 实验使用不同的设计与工艺组合，并在图例中列出各方法的计算资源。

## 原文语义 → 视觉元素映射 / Text-to-visual mapping

| 实验事实或比较问题 | 图中如何读取 | draw.py 中的编码 |
|---|---|---|
| OpenROAD 合法化在一分钟内完成，Greedy 在大设计上明显变慢 | (a) 在 ariane133、ariane136 两组内对读蓝柱的 21、59 s 与红柱的 602、918 s | `LEGAL`、以秒为单位的对数纵轴 |
| 同一设计算整条流程要多久？ | (a)、(b) 的八组柱子逐列对齐，(b) 底部给出设计名与括号中的规模 | `BENCHMARKS`、两面板共用的组中心 |
| 两种 OpenROAD 方法都包含 RePlAce | (b) 同组蓝柱与橙柱的斜线部分上缘等高，整柱顶部标出总秒数 | `OPENROAD`、`COMMON_TOP`、`hatched_area()` |
| Cadence 下的方法使用不同计算资源 | (c) 按设计及工艺分组，颜色区分方法，图例给出 CPU/GPU 配置，柱顶用分钟或小时简写 | `CADENCE_GROUPS`、`CADENCE`、`legend()` |

## 可迁移改造点 / Adaptation guide

1. 更换案例时，更新 `BENCHMARKS` 和 `CADENCE_GROUPS`，再用 `LAYOUT` 调整组距、柱距和绘图区宽度。
2. 每个方法的数据依次为填色、文字色、柱顶纵坐标和显示标签。本复现保留了实测柱顶，以容纳原图标签的取整。迁移到原始秒数数据时，按 `y = zero - decade × log10(seconds)` 计算柱顶。`zero` 和 `decade` 对应各面板传入 `axes()` 的 1 秒位置与每十倍耗时的像素距离。
3. 对共享阶段的累计秒数做相同变换，更新 `COMMON_TOP`。在对数轴上，斜线部分的上缘和整柱顶端分别表示共享耗时与总耗时。
4. 在 `PALETTE`、`FONTS` 和各面板的图例条目中更新配色、字体与资源说明。用于新论文时可移除 `cropped-page-text` 组，该组仅复现原截图左缘的邻栏文字。

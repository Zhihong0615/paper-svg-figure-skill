# 3.5D 封装的斜视图与剖面图 · Paired package views

**来源 / Source** — *COOL: A Cooling-Aware Point Transformer Framework for Thermal Prediction in Advanced 3D/3.5D IC Packaging*, DAC 2026, Figure 2.

**原图注 / Caption**

> Figure 2: The structure of 3.5D integrated chips, a fusion of 2.5D and 3D-ICs. (a) is a 3D schematic view showing the heterogeneous integration of multiple chiplets on a silicon interposer. (b) Cross-sectional view illustrating CoWoS-based packaging with thermal management structures, including heat spreader, TIM, and heat dissipation devices.

**复刻指标 / Fidelity** — 923 × 771 px，前景交并比（ink_iou）0.9906，RGB 平均绝对误差（mae）3.86，92.16% 的像素在每个通道上的误差均不超过 15。

## 适用原文场景 / When to Use

当段落从封装几何过渡到热建模时，可用这对视图回答两个问题：哪些芯粒横向并排、哪些芯粒纵向堆叠？从芯片到冷板，热量经过哪些材料界面？COOL 同时指出密集互连会增加网格划分成本。斜视图中的接点阵列和剖面中的细密通孔展示了这一计算难点的几何来源。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | draw.py / SVG |
|---|---|---|
| 同一中介层上的异构芯粒 | 左侧橙色堆叠与右侧蓝色单片共享底面，两幅图保持左右顺序 | `stacked-chiplets`、`logic-chiplet`、`chiplet-section` |
| 微凸点、TSV 与 C4 凸点 | 小灰点连接芯片，细柱贯穿材料层，大灰点连接中介层和绿色基板 | `contact()`、`embedded-vias`、`section-c4-bumps` |
| 细间距互连带来的几何复杂性 | 剖面保留凸点节距、垂直通孔和 RDL 折线，使接点与布线的关系可见 | `micro_pitch`、`via_routes`、`section-interposer` |
| 灌封材料与底部填充 | 淡黄绿色填充芯片周围空间，金黄色沿焊点间隙分布，色块与图例对应 | `PALETTE['lmc']`、`PALETTE['underfill']`、`section-legend` |
| 界面材料、均热盖与散热装置 | 从芯片向上依次绘制 TIM 1、灰色均热盖、TIM 2 和棕色冷板 | `thermal-assembly`、`section-annotations` |

## 可迁移改造点 / Adaptation Guide

- 修改 `LAYOUT` 中的 `stack_3d`、`base_3d` 与 `logic_3d` 可改变芯粒布局。每个棱柱由前表面左上角、宽度、厚度和投影深度定义。同步调整 `section()` 的芯片矩形，使两幅图中的堆叠顺序一致。
- 改变互连密度时，在 `perspective()` 调整阵列行列数，在剖面中修改 `micro_pitch`、`c4_centers`、通孔位置及 `via_routes` 的端点。
- 替换散热方案时，在 `section()` 中调整 `thermal-assembly` 的材料顺序和厚度，将对应引线移至新界面。材料颜色集中在 `PALETTE`，字族和字号集中在 `FONTS`。

# 双面板分阶段流量对照图 · Paired stacked traffic bars

**出处 / Source**　*Neo: Real-Time On-Device 3D Gaussian Splatting with Reuse-and-Update Sorting Acceleration*, ASPLOS 2026, Figure 5.

**原图图注 / Caption**　“Figure 5. DRAM traffic (GB) required for rendering 60 frames and breakdown of memory bandwidth consumption across 3DGS pipeline stages.”

**复刻指标 / Fidelity**　1038 × 459 px，ink_iou = 0.9477，mae = 4.25。

## 适用原文场景 / When to Use

当论文要回答“换用专用硬件后，总流量下降了多少，原来的瓶颈还在吗？”时，可在相同工作量下按硬件分面、按阶段堆叠。本例固定渲染 60 帧。在 FHD 下，GSCore 的总量降至约 61 GB，仍高于 51.2 的参考线，其中 67% 来自排序。两面板纵轴上限分别为 300 和 90 GB，跨面板比较总量需读取刻度。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应代码 |
|---|---|---|
| GPU 与 GSCore 执行同一工作负载 | 两个并排面板分别标明硬件，各自使用线性纵轴 | `PANELS` 的 `title`、`maximum` |
| 每组渲染 60 帧，分辨率逐级提升 | HD、FHD、QHD 从左到右排列，每根柱的总高表示 DRAM 流量（GB） | `RESOLUTIONS`、`stacks` |
| 三个流水阶段共同产生流量 | 自下而上用深绿、中绿、浅绿表示光栅化、排序、特征提取，两面板共享图例 | `STAGES`、`PALETTE`、`draw_legend` |
| 排序是主要开销，QHD 时占比达 90.8% 和 69.3% | 中绿区内标整数百分比，QHD 分别显示 91% 和 69% | `shares`、`share_baselines` |
| 将高分辨率需求与设备带宽作对照 | 两面板在各自纵轴的 51.2 处绘红色虚线，方便读出越线工况 | `LAYOUT["reference"]`、`draw_panel` |

## 可迁移改造点 / Adaptation Guide

- 替换 `RESOLUTIONS` 和 `PANELS` 中的阶段流量、百分比及注释位置。复刻中的阶段流量由像素边界反算，新研究应填入实测数据。
- 调整 `STAGES` 的堆叠顺序和 `PALETTE` 的色值，保持相同阶段在所有面板中颜色一致。图例按柱体从上到下的阅读顺序排列。
- 为新数据设置 `maximum`、`LAYOUT["reference"]` 和纵轴单位。若参考值以 GB/s 给出，应乘以该组渲染时间（秒）后，再画到以 GB 计的流量轴上。
- 在 `LAYOUT` 中调整面板尺寸和柱宽，在 `FONTS` 中调整字体，再按新标签长度校准图例间距及面板标题位置。

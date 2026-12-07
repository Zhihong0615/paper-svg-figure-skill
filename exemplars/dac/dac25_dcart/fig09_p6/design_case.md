# 按工作负载分组的归一化耗时图 · Normalized runtime by workload

**来源**　*A Data-Centric Hardware Accelerator for Efficient Adaptive Radix Tree*，DAC 2025，图 9。原图注为 “Fig. 9. Normalized execution time”。

**复刻验证**　1150 × 359 px，ink_iou = **0.9413**，mae = **2.16**。画幅保留了参考图左侧面板和图例的裁切。

## 适用原文场景 · When to Use

当性能段落需要比较同一工作负载下多种实现的耗时，并检验这种差距能否跨工作负载复现时，可采用并列柱组。本文指出，处理模型能够减少冗余树遍历，但 DCART-C 相对 ART、SMART 和 CuART 的执行时间优势有限。读者可以在每组内直接比较柱顶，并用右图对数刻度读取倍数差距。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | 绘图入口 |
|---|---|---|
| 不同工作负载下的执行时间 | IPGEO、DICT、EA、DE、RS、RD 各占一组，组内方法顺序固定 | `LABELS`、`SERIES`、`PANELS` |
| ART、SMART、CuART 三种对照实现 | 绿色斜线、橙色方格、紫色反斜线，图例沿用柱体纹理 | `PALETTE`、`swatch()`、`legend()` |
| DCART-C 相对对照方案的收益 | 金色交叉纹柱紧邻三个对照柱，柱顶越低表示归一化耗时越短 | `PANELS` 中每行的第四项 |
| DCART 的归一化参照 | 蓝色菱形柱位于组末，黑色虚线标出参考位置，右图对应 1 倍 | `swatch()`、`axes()` |
| 跨数量级的耗时差异 | 右图用十进制对数纵轴，主刻度标为 10⁰、10¹、10² | `axes()` 的对数分支 |

## 可迁移改造点 · Adaptation Guide

- **替换实验数据**　`PANELS` 保存从图中量得的柱顶像素纵坐标。迁移时，先将新耗时除以选定基准，再按该面板的线性或对数尺度换算为纵坐标，同步更新 `axes()` 的刻度与参考线。
- **更换方法或工作负载**　修改 `SERIES`、`LABELS` 和各面板的数据行。若组数或组内方法数变化，同时调整 `BAR_EDGES`、横轴刻度、标签位置和图例间距。
- **改变输出规格**　`LAYOUT` 控制画布、裁切边界、组距、线宽和纹理间距。`FONTS`、`ADVANCES` 控制字号与字距。新图可通过调整面板起点和画幅展示完整左轴。

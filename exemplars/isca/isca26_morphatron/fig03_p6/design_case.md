# 同一硬件的多种执行形态 · One substrate, multiple execution modes

**论文**　*Accelerator Polymorphism: Transcending Domain-Specific Architectures with Robotics*，ISCA 2026，第 6 页，图 3。

**图注**　“Accelerator polymorphism in Morphatron, a multi-core accelerator.”

**复刻验证**　1982 × 535 px，ink IoU **0.9809**，MAE **3.46**（RGB 通道范围 0–255）。

## 适用原文场景 · When to use

当原文声称同一组计算核可以承担不同工作负载时，读者需要看清哪些硬件被复用，以及每种模式下数据如何流动。本图先用面板 (a) 建立物理位置参照，再在相同布局上叠加两种执行形态。读者可以沿着同一个核观察它在 (b) 中如何参与跨核阵列，又在 (c) 中如何执行独立指令流。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中编码 | Python 绘图入口 |
|---|---|---|
| 二维 Morpha Core 网格共享同一物理基底 | 三幅图复用两列四行的核、流水级和存储子块，(a) 按行给核编号 | `substrate()`、`pipeline()`、`CORE_BOXES` |
| 32 字节宽的电路交换互连与独立的 32 位控制网络 | (a) 的粗绿线连接数据通路，细粉线从控制器分支到各核 | `physical()`、`PALETTE` |
| Systolic morpha 通过流水寄存器横向传数，并通过全局互连跨核传数 | (b) 的向右箭头贯穿核行，向下箭头跨越核行并落到输出缓冲区，灰色底纹标出停用区域 | `systolic()`、`arrow()` |
| Graph morpha 中每个核为一组顶点执行自己的 SIMD 指令流 | (c) 用一种颜色标记同一核内的连续处理区段，以颜色区分八个核 | `graph()`、`GRAPH_COLORS` |
| 控制器、DMA 和全局缓冲区为各模式提供共享支持 | 左侧保留 Global Buffer 2，底部保留控制器、数据搬移引擎和 Global Buffer 1，形成跨面板的位置参照 | `shared_services()` |

## 可迁移改造点 · Adaptation guide

- **更换硬件组织**时，在 `frontend()`、`queue()`、`pipeline()` 中修改单核结构。调整核数时，同步修改 `substrate()` 的行列循环、`LAYOUT` 的间距和 `CORE_BOXES` 的标签覆盖范围。
- **更换运行模式**时，复用 `substrate()` 和 `shared_services()`。规则阵列在 `systolic()` 中调整箭头的起点、跨度和方向。独立指令流在 `graph()` 中调整每核颜色与覆盖区段。
- **更换术语或版式**时，在 `draw()` 调整面板标题与坐标，在 `FONTS`、`PALETTE` 调整字体与色彩。新标签可采用字体默认字距，需要精确排版时再设置 `LABEL_POSITIONS` 或 `CAPTION_POSITIONS`。

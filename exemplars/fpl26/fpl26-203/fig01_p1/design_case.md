# 资源–精度 Pareto 前沿与预算偏差插图 · Resource–accuracy frontier with budget-offset inset

**来源 / Source** — *RQP: Resource-Oriented Quantiser Pruning for Neural Networks on FPGAs*, FPL 2026, Fig. 1. 复刻尺寸为 1021 × 597 px。最终 **ink_iou = 0.9019**，**mae = 2.14**（RGB 通道值范围 0–255）。

**原图注 / Caption**

> Fig. 1. Accuracy versus LUT consumption for High Level Features (HLF) JSC models on the CERNBox dataset. Square markers correspond to prior implementations. Green and blue circles denote the frontiers identified by HGQ through monotonic resource reduction with 200k and 6k training epochs. Red circles denote the frontiers achieved by RQP with 6k epochs.

## 适用原文场景 / When to use

当论文声称某方法在相近硬件资源下获得更高测试精度时，可用这类图呈现整条设计前沿。在本例中，读者可在同一 LUT 用量处纵向比较 RQP 与 HGQ，也可沿固定精度水平横向比较所需资源。若还要解释如何从多个训练检查点中选出预算目标下的代表设计，插图可单独展示候选点及其预算偏差。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 论文中的概念 | 图形编码 | Python 对应项 |
|---|---|---|
| 已实现加速器的 LUT 用量横跨多个数量级 | 主图横轴取对数，纵轴以百分数表示测试精度 | `main_xy`, `draw_main` |
| 三种训练配置的设计前沿 | 有序检查点用同色线连接。按图例，蓝色为 HGQ2 200k，绿色为 HGQ2 6k，红色为 RQP 6k | `BLUE_FRONTIER`, `GREEN_FRONTIER`, `RED_FRONTIER` |
| 已发表的独立实现 | 各实现用带细边的彩色方块表示，右侧图例给出方法及出处 | `PRIOR_POINTS`, `square`, `LEGEND` |
| 选定资源区域的候选检查点 | 框与虚线将主图区域连至插图。插图横轴改为 EBOPs offset，零线标出目标预算，纵轴以小数表示精度 | `focus-region` SVG 分组，`inset_xy`, `*_SAMPLES` |
| 目标 EBOPs 下选出的最佳精度点 | 黑边红星标出选中点，并在图例中重复该符号 | `star`, `draw_inset` |

原图注与可见图例的蓝绿顺序有出入，复刻采用图例的对应关系。代码中的坐标由论文图形几何换算，用于绘图复现。

## 可迁移改造点 / Adaptation guide

1. 将各 `*_FRONTIER` 替换为按资源用量排序的“资源数、精度百分数”数据对，并更新线段起点 `*_START`。将引用实现填入 `PRIOR_POINTS`。
2. 将“预算偏差、精度小数”数据对填入 `*_SAMPLES`。在 `draw_inset` 中用 `inset_xy` 定位新选中点的星标，在 `draw` 中更新关注框与连接线。
3. 在 `LAYOUT` 中调整绘图区、坐标原点、单位间距及点半径，并在 `draw_main`、`draw_inset` 中同步更新刻度、网格与轴标题。通过 `LEGEND`、`PALETTE`、`FONTS` 调整标签、配色与字体。

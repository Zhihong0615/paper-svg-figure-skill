# 双视角运行时间构成图 · Paired 100% stacked bars

**出处 / Source**　*Accelerator Polymorphism: Transcending Domain-Specific Architectures with Robotics*，ISCA 2026，图 1，第 3 页。

**原图注 / Caption**　“Fig. 1: Runtime breakdown of (a) data-access schemas, and (b) forms of parallelism.”

**复现指标 / Fidelity**　969 × 437 px，ink IoU **0.9449**，MAE **3.85**（0–255 灰度尺度）。柱段占比由原图边界估算。

## 适用原文场景 · When to use

当论文需要解释“同一组工作负载为何需要不同的加速能力”时，可将每个工作负载的总耗时分别按访存模式和并行形式归一化。读者可以在面板内比较不同机器人的主要耗时来源，再按相同的横轴顺序跨面板查找同一机器人。两幅图分别给出各自的占比；某一访存模式与某一并行形式的重叠耗时需要联合数据才能确定。

## 原文语义 → 视觉元素映射 · Text-to-visual mapping

| 原文概念或论点 | 视觉编码 | 对应代码 |
|---|---|---|
| 六种 RoWild 工作负载具有不同的运行时间构成 | 两个面板沿用同一工作负载顺序，每根柱的全高均为 100% | `ROBOTS`、`shares` |
| 数据无关的规则访存在六种机器人中的四种未占主导 | (a) 将该类置于黑色柱底，可从共同的零基线比较。两种半规则访问分别用中灰和深灰表示 | `PANELS["access"]`、`TONES` |
| PatrolBot 和 HomeBot 以细粒度并行为主，FlyBot 的任务级并行占比更高 | (b) 黑色柱底表示细粒度并行，浅灰柱顶表示任务级并行。两个类别分别具有共同的下、上基线 | `PANELS["parallelism"]` |
| 两种分类均有四类，但含义不同 | 每个面板单列图例，条目从上到下对应柱段从上到下的顺序 | `plot()`、`names`、`LABELS` |

## 可迁移改造点 · Adaptation guide

- 修改 `ROBOTS` 和每个面板的 `shares`。每行依次填写从底到顶的四类百分比，总和为 100。零值省略该柱段。
- 改动 `names` 时同步更新 `LABELS` 中的可见图例文字。更换工作负载时调整 `robot` 标签的位置和换行。原标签的光学字距保存在 `TYPE_POSITIONS` 中，新词使用字体默认字距。
- 用 `frame`、`bar_edges` 和 `legend` 设置坐标区、柱宽及图例位置。用 `LAYOUT`、`PALETTE`、`FONTS` 调整画布、灰阶和字体。

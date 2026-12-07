# 共享横轴的双指标折线图 · Paired scaling curves

**来源**　*Pimba: A Processing-in-Memory Acceleration for Post-Transformer Large Language Model Serving*，MICRO 2025，图 15。

**Caption**　“Latency and memory usage of NeuPIMs and Pimba as the number of generated output tokens increases with batch size 128.” 此处按图例还原了原文提取时乱码的系统名 Pimba。

**复刻指标**　917 × 430 px，ink_iou = 0.8977，mae = 2.49（RGB 通道取值 0–255）。

## 适用原文场景 · When to Use

当段落同时讨论“谁的开销更低”和“开销随负载如何增长”时，可将两个不同单位的指标并列展示。本文在 Zamba2 70B、批大小 128 的条件下比较两个系统。读者沿横轴观察增长趋势，在同一输出长度处比较两条线的高度差。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 论文中的概念或主张 | 图中如何读取 | 对应代码 |
|---|---|---|
| 生成长度从 1 增至 1,024 tokens | 两个面板使用相同的五个横坐标，每个标记代表一个观测点 | `TOKENS`、`panel()` |
| Pimba 与 NeuPIMs 在相同条件下比较 | 珊瑚色圆点和青绿色方块分别标识两套系统，顶部共用图例 | `SYSTEMS`、`PALETTE`、`marker()` |
| Pimba 的延迟始终较低，两者均随长度增加而上升 | 左图以 ms 为单位，圆点在每个输出长度处均低于方块 | `PANELS[0]`，范围 48–64 ms |
| Pimba 始终使用更少内存 | 右图以 GB 为单位，两条曲线的纵向间距随长度增大 | `PANELS[1]`，范围 0–80 GB |

论文将延迟优势主要归因于状态更新卸载，将内存优势与低精度状态及 KV 缓存联系起来。图中纵向间距表示整个系统的测量差异。

## 可迁移改造点 · Adaptation Guide

- 将新实验的采样点写入 `TOKENS`，按相同顺序填写 `PANELS` 中各系统的测量值。当前数组由图中点位还原，使用新实验时应换成原始数据。
- 在 `PANELS` 中修改纵轴标题、单位和范围。两图保持相同横轴，并在图注说明固定的实验条件。
- 系统改名或换色时，同步更新 `SYSTEMS`、序列键、`PALETTE` 和 `build()` 中的图例。版面尺寸和字距分别由 `LAYOUT` 和 `FONTS` 控制。

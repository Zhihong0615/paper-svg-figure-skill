# 双指标训练轨迹矩阵 · Paired training trajectories by resource budget

**论文来源 / Source**　*RQP: Resource-Oriented Quantiser Pruning for Neural Networks on FPGAs*, FPL 2026, Fig. 4, p. 4.

**原图图注 / Caption**

> Fig. 4. Comparison of pruning trajectories under different target EBOP budgets. The upper row shows test accuracy during training, and the lower row shows the corresponding observed EBOPs. Results are compared between the proposed method and five pruning baselines, namely SNIP, Random, Reallocation, Magnitude, and GraSP, under target budgets of 400, 1551, 2585, and 6839 EBOPs.

**复现指标 / Fidelity**　1970 × 596 px，ink_iou **0.9341**，mae **1.99**。48 条曲线采用论文 PDF 中的矢量折线坐标。

## 适用原文场景 / When to use

当论文同时讨论“资源开销是否逼近预算”和“逼近预算时精度能否恢复”，可把同一训练轮次上的两项观测上下对齐。本例中，沿 400 EBOPs 一列可以看到各方法的开销逐渐接近预算，而 Random 的精度长期停在约 0.2；横向移到 6839 EBOPs，同组方法的精度曲线则聚集在约 0.75。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码 | 在图中如何读取 |
|---|---|---|
| 四档目标预算 | 每列一个预算，标题为 Target 加数值 | 从左至右观察约束放宽带来的变化 |
| 剪枝后的精度恢复 | 上排 Accuracy，六条逐轮折线 | 比较恢复速度、平台高度与短时跌落 |
| 实测资源趋近预算 | 下排 EBOPs，黑色水平点线标出对应预算 | 比较曲线与点线的间距、交叉及晚期波动，各列纵轴量程不同 |
| 同一训练过程的两种观测 | 两排共用 0–3500 的 Epoch 位置 | 在同一横坐标对照资源变化与精度表现 |
| RQP 与五个基线，Reallocation 用于谱约束消融 | 红、蓝、绿、橙、紫、灰分别表示 Proposed、Random、Magnitude、Reallocation、SNIP、GraSP | 在同一预算下对照红线与橙线，观察完整方法与消融变体的差异 |

## 可迁移改造点 / Adaptation guide

- **换数据。** 原图通过 `read_trajectories()` 从本地论文读取曲线，`draw_series()` 使用 `PDF_COLUMNS`、`PDF_ROWS` 完成坐标变换。迁移至实验日志时，可按预算、指标、方法分组，将 epoch 和观测值映射到面板宽高。
- **换资源约束。** 在 `BUDGETS` 和 `RESOURCE_LIMITS` 中改预算与显示范围，并按新纵轴计算 `draw_panel()` 的参考线高度。准确率面板可独立设下限，原图第二列约从 0.18 开始。
- **换方法与版式。** 在 `METHODS`、`PALETTE` 中统一方法顺序与配色，在 `LAYOUT`、`FONTS` 中改面板位置和字号。改变尺度时同步更新网格位置及刻度间隔。

# 双面板帕累托前沿与推荐工作点 · Paired Pareto fronts with selected operating points

**论文来源 / Source**　*NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference*，FPL26，图 8，第 6 页。

**原图注 / Caption**　“Fig. 8: Round 2 DSE: Pareto-front evaluation of recommended crossbar sizes for Proposed-1 and Proposed-2 across DL performance and FPGA flexibility.”

**复刻指标 / Fidelity**　1077 × 488 px，ink IoU **0.9509**，MAE **1.77**（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

适合解释“经过第一轮筛选，第二轮为什么选择这两个工作点”的实验段落。本例先按跨工作负载的 EDAP 几何平均值筛出五种交叉阵列尺寸，再固定 FPGA 规模、扫描分配给 IMC 的面积。双面板让读者在各自的候选组内，同时读取 DL 吞吐量、非 DL 性能退化和面积预算，并找到后续端到端评估采用的配置。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文语义 | 视觉编码 | 对应代码 |
|---|---|---|
| 五种入围尺寸分两组评估 | 左图三种形状，右图两种形状，各面板单独列图例 | `PANELS[*].series`、`draw_legend` |
| 通用 FPGA 的灵活性损失 | 横坐标为 1 − FlexScore，以百分数显示，两图共用范围 | `LAYOUT["xlim"]`、`xmap` |
| DL 推理吞吐量 | 纵坐标为 inference/s，各面板标出自己的刻度 | `ystep`、`ticks`、`ymap` |
| 逐步增加 IMC 的 FPGA 面积份额 | 点的填充色对应右侧离散色带，色带边界标明面积百分比 | `samples` 的第三列、`AREA_BREAKS`、`PALETTE["area"]` |
| 第二轮评估得到的前沿 | 黑边标记由灰线连接，其他测量点淡化 | `frontier`、`draw_panel` |
| 两个端到端评估工作点 | 绿色圆环与箭头定位选点，文本框给出 1024×128 / 23% 和 1024×256 / 16% | `pick`、`area`、`draw_note` |

## 可迁移改造点 / Adaptation Guide

1. 在 `PANELS` 中替换组名、尺寸与测量值。`samples` 的每条记录依次为退化百分数、吞吐量、色阶索引。本复刻的坐标由原图读出，新论文可直接填入实验数据。
2. 按新实验的优化目标确定前沿，将点按连线顺序写入 `frontier`。用 `pick` 保存选点的系列索引和点索引，`area` 填该点的实际面积百分比，使标注能给出比分档颜色更精确的数值。
3. 在 `AREA_BREAKS` 和 `PALETTE["area"]` 中同步设置分档边界和颜色。用 `LAYOUT`、`ystep`、`ticks` 和 `FONTS` 调整版面与刻度。移动标注时，同时调整 `draw_note` 的框位置和箭尾坐标。

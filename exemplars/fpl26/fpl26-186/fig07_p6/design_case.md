# 带晋级标记的横向排名图 · Ranked horizontal bars with a shortlist

**来源 / Source**　*NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference*，FPL 2026，第 6 页，图 7。  
**原图注 / Caption**　“Fig. 7: Round 1 DSE: Crossbar sizes ranked by EDAP.”  
**复现指标 / Fidelity**　971 × 690 px，ink_iou = 0.9528，mae = 1.19。

## 适用原文场景 / When to Use

当论文先用一个跨工作负载的综合指标给候选设计排序，再从中筛选下一轮实验对象时，可用此图同时呈现分差与入选名单。本文比较了 12 种交叉阵列在 6 个全连接工作负载上的表现。前五名的行数均至少为 512，作者将其优势归因于多数工作负载可在块内完成激活，从而省去 CLB 激活开销。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应实现 |
|---|---|---|
| 12 种交叉阵列的几何平均 EDAP 得分 | 每行一种尺寸，共用零点；按得分从高到低排列，条长表示归一化得分 | 有序的 `ROWS` 与 `score_x()` |
| 前五名晋级第二轮 | 绿色条、粗体标签和星号共同标记入选配置；其余七行使用蓝条和常规字重 | `advanced` 字段控制 `draw_rows()` 的样式 |
| 图中标明的最佳参考值 1.0 | 在 1.0 处画竖向灰色虚线，横轴标题说明参照值 | `unit-score-reference` 组与 `AXIS_TITLE` |
| 第二组用于接近等面积的对照 | 在第 3、5 名条尾以红字标出面积分别为 Azure-Lily DPE 的 84%、115% | `ROWS` 的面积百分比与 `PALETTE["note"]` |

## 可迁移改造点 / Adaptation Guide

按新实验的排序重填 `ROWS` 中的尺寸、得分、晋级状态和可选面积百分比。本例得分由原图条尾反算；迁移时应填入实验数值。若归一化基准改变，需同步修改 `AXIS_TITLE`、参考线位置和 `draw_axes()` 的刻度。候选数量或标签长度变化时，用 `LAYOUT` 的行距、条高、左边界和画布尺寸调整排版；字体与色彩分别由 `FONTS` 和 `PALETTE` 控制。

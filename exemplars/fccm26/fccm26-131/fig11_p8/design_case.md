# 双指标归一化分组柱图 / Paired normalized bar charts

**论文来源**　*ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA*，FCCM 2026，图 11，第 8 页。

**Caption**　“Figure 11: Normalized throughput and energy efficiency across varying input resolutions. The GPU baseline is normalized to one.”

**复现指标**　1049 × 678 px，ink_iou = 0.9208，MAE = 3.36。

## 适用原文场景 / When to Use

当实验段落同时报告不同负载下的逐项表现和跨负载平均收益时，可用此图型。原文将低分辨率下的加速归因于短序列难以充分利用 GPU 并行核心。读者可以先看 ViM-t 在 96 × 96 时超过九倍的吞吐量，再沿横轴查看收益如何随分辨率提高而缩小，最后读取各模型的平均收益。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | 对应源码 |
|---|---|---|
| 量化 GPU 为基准，ViM-Q 为待比较的 FPGA 实现 | 每对柱的左侧深蓝柱固定为 1，右侧绿柱表示相对于 GPU 的倍数 | `panel()`、`PALETTE`、`Panel.gains` |
| 随图像分辨率变化的吞吐量与能效 | 上下两图使用相同类别顺序，纵轴上限分别为 10 和 120 | `PANELS`、`CATEGORIES` |
| ViM-t 与 ViM-s 经历相同的分辨率扫描 | 每幅图内用竖虚线分隔模型，以斜体标记名称 | `MODELS`、`Panel.divider` |
| 两模型的平均吞吐量为 4.96×、2.14×，平均能效为 59.8×、26.1× | 每组末尾的 Average 柱旁以橙色数字和向下箭头标出倍数 | `Panel.averages`、`callout()` |

## 可迁移改造点 / Adaptation Guide

- 用新实验的模型和输入条件替换 `MODELS` 与 `CATEGORIES`。将各模型的归一化数据按类别顺序填入 `Panel.gains`，保留末尾的 `Average` 类别，并同步更新 `Panel.averages`。本复现的逐分辨率柱高来自图像测量，四个平均倍数取自正文。
- 在 `PANELS` 中更新指标名、纵轴上限、刻度步长和网格线位置。调整分组宽度时，同步更新分隔线和模型标题的位置。
- 用 `LAYOUT` 调整画布、柱宽和描边，用 `PALETTE` 和 `FONTS` 调整配色和字体。运行 `python3 draw.py` 重新生成可编辑 SVG。

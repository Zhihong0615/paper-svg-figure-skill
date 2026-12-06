# 段落交界处的引图句 · Figure callout at a paragraph break

**论文来源 / Source**　*NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*，FCCM 2026，第 4 页引出 Figure 9 的正文片段。第 5 页图注标题为 “Fig. 9: Remote task server architecture.”

**复刻指标 / Fidelity**　1023 × 151 px，ink_iou = 0.9483，mae = 0.95（0–255 灰度尺度）。

## 适用原文场景 / When to Use

当论文从调度策略转入硬件实现时，可用这种正文裁片保留两段之间的关系。这里上一段收束于本地网络负载已均衡时的服务器行为，下一段以缩进引出远程任务服务器的内部设计。裁片在 “shown in” 处结束，图号和架构图位于裁片之外。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文线索 | 视觉编码 | draw.py 中的位置 |
|---|---|---|
| 本地网络已均衡，服务器退出跨 FPGA 负载均衡 | 顶部仅露出上一行字脚，下一行完整保留 “load balancing.” 和句号 | `previous-sentence`、`paragraph-ending`、`crop_top` |
| “The internal design” 开始新段落 | 首字母 T 比上一行左缘右移约 39 px，形成首行缩进 | `architecture-introduction` 的首字符横坐标 |
| “remote task server is shown in” 引出 Figure 9 | 使用同一正体衬线字和基线，以原栏宽的间距将 “in” 排至右缘 | `FONTS["body"]`、`LINES` 末行 |

## 可迁移改造点 / Adaptation Guide

在 `LINES` 中替换各行的文字、基线和字符横坐标，空格也占一个坐标。保留原版面时可从源文档取得字符位置，再换算成裁片像素。修改 `LAYOUT` 中的宽、高和 `crop_top` 可调整取景范围。更换出版物样式时，调整 `FONTS`、`font_size` 和 `PALETTE`，再运行 `python3 draw.py`。

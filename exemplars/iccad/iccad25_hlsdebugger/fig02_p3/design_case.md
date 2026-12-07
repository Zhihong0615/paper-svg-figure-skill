# 双阶段数据集生成流程图 · Two-stage dataset generation flow

**来源 / Source**　*HLSDebugger: Identification and Correction of Logic Bugs in HLS Code with LLM Solutions*, ICCAD 2025，图 2，第 3 页。

**原图图注 / Caption**

> Fig. 2: Our proposed dataset generation flow in HLSDebugger. It consists of two parts: 1) unsupervised dataset collection and 2) supervised bug dataset generation. The second supervised dataset generation process consists of three sub-steps: 1 Function analysis, 2 Bug insertion procedure, 3 Debugging strategy analysis.

**复现指标 / Fidelity**　1963 × 355 px，ink_iou = 0.9997，mae = 2.90。

## 适用原文场景 / When to Use

当方法段落需要解释“正确样本从哪里来，又如何转为带标注的训练样本”时，可使用此图式。本文先收集正确的 HLS 代码，再让 GPT-3.5 通过多步提示插入逻辑错误。阶梯状分区让读者能沿箭头找到阶段之间传递的功能级代码。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python / SVG 对应项 |
|---|---|---|
| 无监督收集与有监督生成 | 淡绿、淡黄两个区域用阶梯形边界分隔，标题分别位于上、下边缘 | `PALETTE`、`LAYOUT`、`collection-fields` |
| 基准测试代码与 GitHub 原始代码 | 两行灰框区分来源。下方分支先经过漏斗，再向上汇入去重节点 | `benchmark`、`raw-code`、`filter`、`deduplicate` |
| 以正确代码为基础生成错误样本 | 功能级代码框向下连接 GPT-3.5，模型框向右引出多步提示线 | `functional-code`、`language-model`、`flow-connectors` |
| 功能分析、错误插入、调试策略分析 | 三个桃色步骤框以编号和横向箭头标明顺序。各框的向下箭头落在同一条提示线上 | `STEPS`、`arrow()` |
| 每个样本包含错误代码、正确代码及错误信息 | 右端高灰框以文档图标和两行标签概括识别与纠错数据 | `output`、`file-icon`、`LABELS` |

## 可迁移改造点 / Adaptation Guide

- **修改输入来源或产物**　编辑 `LABELS` 的文字与基线位置，在 `BOXES` 中调整框宽，并用 `draw_icons()` 替换图标。
- **改变步骤数**　在 `BOXES` 中配置对应节点，在 `STEPS` 中按执行顺序填写节点名、编号圆心、标签及下划线长度。同步调整 `draw()` 中横向箭头与向下箭头的端点。
- **重排阶段**　调整 `LAYOUT` 的画布、背景范围及三个 `split_` 参数，使分界线穿过阶段交接处。用 `PALETTE` 和 `FONTS` 统一配色和字体，然后运行 `python3 draw.py` 生成 SVG。

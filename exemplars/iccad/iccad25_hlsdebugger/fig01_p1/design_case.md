# 调试流程对照图 · Sequential vs. branched debugging

**原型与来源**　上下两幅共享同一段有缺陷的代码，分别展示顺序文本生成与多任务编码器–解码器。来源为 Jing Wang 等，*HLSDebugger: Identification and Correction of Logic Bugs in HLS Code with LLM Solutions*，ICCAD 2025，Fig. 1。

**原图图注**　“Comparison between traditional LLM solutions on debugging tasks and our customized debugging structure on HLS code. Our solution in (b) is faster, more accurate, and offers improved performance robustness.”

**复现验证**　1107 × 809 px，ink_iou **0.9867**，mae **3.73**。按通道最大误差 ≤ 15 统计，匹配像素占 **93.39%**。

## 适用原文场景 / When to use

当方法段落指出“前一步的显式预测出错，会影响后一步生成”，并引入共享中间表示来缓解这种误差累积时，可用同一输入贯穿两个面板。本文以未初始化的变量为例，让读者从错误声明一直追踪到定位结果和修复语句。上下对照解释数据流如何变化，准确率与速度的实测增益由实验结果给出。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码 | 对应绘图结构 |
|---|---|---|
| 相同的 HLS 输入 | 两行左端重复同一代码卡，用红色标出 `int m;` | `traditional-input`、`debugger-input`、`PALETTE["bug"]` |
| 先定位、再修复的文本生成 | 上排代码与提示词用加号连接，单一 LLM 输出同一张卡中的 Identification 与 Correction | `traditional-prompt`、`traditional-llm`、`traditional-response` |
| 编码器显式学习识别缺陷 | 下排的上下文表示分出两支，分别预测类型和位置。两张结果卡把类型 INIT 与出错行对应起来 | `context`、`type-head`、`location-head` |
| 解码器利用编码器的软表示 | 上下文框向下连接解码器，长箭头通向修复代码 `int m = 0;` | `decoder`、`correction-output`、`LAYOUT["arrows"]` |
| HLS 工具补充定位线索 | 下方独立输入卡分别向上、向右连接编码器和解码器 | `tool-information` |

## 可迁移改造点 / Adaptation guide

- **更换案例**时，在 `LABELS` 中同步修改两处输入、类型、定位和修复结果。每段文字包含基线、字号与排版宽度，替换长句后需一并调整宽度和换行。
- **更换任务分支**时，调整 `LAYOUT["documents"]` 中的输出卡、`build()` 中的预测头，以及 `LAYOUT["arrows"]` 中的起止点。箭头方向由端点自动推导。
- **调整版式**时，用 `LAYOUT["bands"]` 统一设置输入、处理、输出三区。用 `PALETTE` 和 `FONTS` 调整颜色与字体，用 `UNDERLINES` 匹配标题宽度。模型图标由 `robot()` 的位置和比例控制。

# 多任务编码器–解码器与联合监督 / Multitask encoder–decoder with joint supervision

**论文来源**　*HLSDebugger: Identification and Correction of Logic Bugs in HLS Code with LLM Solutions*，ICCAD 2025，图 5。

**原图图注 / Caption**

> Fig. 5: The interaction between the HLS encoder and HLS decoder within HLSDebugger, along with the ensemble combined loss. The total loss function is the sum of the bug type prediction loss, bug location loss, and bug correction loss.

**复现指标**　1092 × 628 px，ink IoU **0.9437**，MAE **4.11**。每个像素三个通道的误差均在 15 以内的比例为 **91.98%**。

## 适用原文场景 / When to Use

当方法段同时解释“同一输入如何支持多个预测任务”和“每个任务如何获得监督”时，可采用此图式。本文中，错误类型是整段代码的属性，错误位置需要逐 token 判断，修复片段则由解码器逐 token 生成。上半图呈现三种计算过程，下半图用同一条 HLS 指令的不同版本展示训练标签与损失。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文语义 | 图中编码 | 对应 SVG 组 |
|---|---|---|
| HLS 编码器读取含错代码 | 左侧折角卡保留 pragma 和错误参数，空心箭头指向编码器。粉色块与省略号表示重复层 | `buggy-input`, `encoder` |
| 代码级表示预测错误类型，token 表示识别位置 | 两种表示分别连接虚线框内的两个预测头，右侧输出 DID 与定位到的代码行 | `encoded-representations`, `prediction-heads` |
| 解码器通过交叉注意力读取编码上下文 | 橙色折线从编码表示分支接入多个解码层 | `cross-attention`, `decoder` |
| 以历史 token 为条件生成下一个 token | 黑色回路线将生成的 cₖ 接回前缀，右箭头通向生成片段 | `autoregressive-decoding`, `bug-correction-generation` |
| 三项任务共同训练 | 底栏并列类型标注、正确片段与错误片段，分别为类型预测、修复生成和位置识别提供监督。底行保留原图的三项损失及编号 | `supervision-examples`, `combined-loss` |

## 可迁移改造点 / Adaptation Guide

- 在 `network()` 替换输入样例和表示符号。若新模型采用一次性预测，可移除 `autoregressive-decoding` 回路，并更新输出连线。
- 在 `outputs()` 填入模型的实际预测，在 `training()` 单独填入监督样例。原图保留了预测值 `dim=4`、正确标注 `dim=1` 和含错输入 `dim=2` 的区别。
- 用 `LAYOUT` 调整画布和主面板，用 `PALETTE` 调整填色与描边。默认字体由 `FONTS` 控制，原标签的字形与字距微调保存在 `TYPE_FIT`、`KERNING` 中。改写标签后运行 `python3 draw.py` 即可重新生成 SVG。

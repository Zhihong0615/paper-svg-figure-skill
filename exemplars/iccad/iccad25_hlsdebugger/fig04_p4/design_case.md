# 共享编码器的双粒度预测与监督 · Dual-granularity encoder supervision

**来源 / Source**　*HLSDebugger: Identification and Correction of Logic Bugs in HLS Code with LLM Solutions*，ICCAD 2025，Fig. 4。

**原图注 / Caption**

> Fig. 4: The inference and training schematic for HLS Encoder. Given the tokenized HLS buggy code, we begin by concatenating the [CLS] token at the beginning. The [CLS] token represents the code context, which will later be used by the MLP head to predict the bug type.

**复刻指标 / Fidelity**　1104 × 619 px，ink_iou = 0.9979，mae = 2.73。

## 适用原文场景 / When to Use

当方法段同时回答“整段代码有什么错误”和“错误出现在哪里”时，可用此图解释同一编码器如何为两个任务生成不同粒度的表征。若训练段还描述了如何把人工标注的错误片段与分词结果对齐，下方的标签流程可直接说明每个预测头的监督信号来自哪里。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文中的语义 | 图中的编码 | Python 对应位置 |
|---|---|---|
| 在 N 个代码 token 前拼接 [CLS] | 输入栈以黄色 [CLS] 开头，浅桃色矩形与省略号表示可变长度的 token 序列 | `stack()`、`LAYOUT["input_stack"]` |
| Transformer 编码器产生上下文化表征 | 编码器图标前后的栈一一对应，输出端保留全局向量与逐 token 向量的区分 | `inference()`、`LAYOUT["encoded_stack"]` |
| 全局向量用于判断错误类型，各 token 向量用于定位错误 | 上支路从全局向量通向 Bug Type Prediction，下支路从 token 向量通向 Token Prediction，各经过一个 MLP | `cls-head`、`token-head` 两个节点 |
| 错误片段与错误说明构成两种监督 | 底部保留带错 pragma 和注释。Word Label 对齐为 Token Label，Bug Label 提供类别监督。双向箭头连接标签及对应预测 | `training()`、`note()`、`loss-connections` 分组 |

## 可迁移改造点 / Adaptation Guide

- **换案例**　在 `LABELS` 更新 `code-*`、`snippet` 和 `info-*` 的文字与基线。长代码可拆行，并调整 `note()` 调用中的面板宽高和标题下划线端点。
- **换任务**　在 `inference()` 中成对调整表征、预测头与输出，再在 `training()` 中为每个输出连接对应标签。保留上下支路的粒度对应关系。
- **换版式**　在 `LAYOUT` 中修改画布、分区和 token 栈的位置，用 `arrow()` 的起点、尖端与宽度参数重排连线。两类表征的配色由 `PALETTE` 统一控制。

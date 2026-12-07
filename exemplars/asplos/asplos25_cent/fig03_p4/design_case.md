# 三级放大架构图 · Generation, decoder, and block dataflow

**来源 / Source**　*PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference*, ASPLOS 2025, p. 4, Fig. 3.

> Figure 3. (a) Prefill stage encodes prompt tokens in parallel. Decoding stage generates output tokens sequentially. (b) LLM contains N× decoder transformer blocks. (c) Llama2 model architecture.

**复刻校验 / Fidelity**　982 × 1037 px，ink_iou = 0.9990，mae = 2.15。

## 适用原文场景 / When to Use

当段落先描述推理如何随时间推进，再解释每步复用哪些层，最后追踪某一层的张量依赖时，可采用此构图。三栏分别回答“何时执行”“哪个模块重复”“数据如何流动”。跨栏虚线指示放大范围，栏内实线箭头指示执行顺序或数据依赖。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 组件 |
|---|---|---|
| Prefill 并行编码 prompt，decoding 逐 token 生成 | 完整 prompt 进入第一组 Decoder；在后续组之间标出 useful、tool，左侧阶段箭头标明时间范围 | `generation_example` |
| 每一步包含嵌入、N 个 decoder block 和采样层 | 中栏将单步展开；× N 紧邻重复块，输出嵌入和采样位于框外 | `decoder`、`zoom_guides` |
| Self-attention 和 FFN 均配有残差与归一化 | 绿色计算框接黄色 Add & Norm；旁路箭头绕过绿色框，在黄色框处汇合 | `decoder`、`arrow` |
| 权重投影产生 Q、K、V | 归一化输入分成三路，蓝色叠片表示各头的投影权重；旋转位置编码标在 Q、K 两路下方 | `attention_projections`、`projection_stack` |
| Llama2 的注意力与 FFN 数据依赖 | 桃色叠片区分历史 K/V 缓存，橙色短线表示分数；下半部用带圈运算符表示逐元素乘法与残差加法 | `attention_cache_and_output`、`gated_ffn`、`operator` |

## 可迁移改造点 / Adaptation Guide

- **替换生成示例。** 在 `generation_example` 中修改 prompt、输出词和 `decoder_rows`，同步调整分组框与阶段箭头的位置。
- **替换模型结构。** 在 `decoder` 中调整层顺序与残差接入点；在右栏对应函数中修改投影、缓存读写方向或门控分支。若放大对象改变，同时移动 `zoom_guides` 的端点。
- **调整样式。** `PALETTE` 控制颜色，`FONTS` 和 `LAYOUT` 控制字体、画布、框线与箭头。已有标签的字距记录在 `TEXT_OFFSETS`，新标签默认使用字体自身的字距。

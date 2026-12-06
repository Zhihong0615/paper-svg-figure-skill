# 共享缓冲区与算子流水线 · Shared-buffer accelerator architecture

**论文来源**　*LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs*，FCCM 2026，第 5 页，图 6。

**Caption（所给节选）**　“Fig. 6. engine with global buffer, a dataflow attention engine, and special functions (SwiGLU, LayerNorm) with pipelined operations.”

**复刻指标**　854 × 804 px，ink_iou = 0.9764，mae = 2.12。

## 适用原文场景 · When to Use

适合从算子描述转向整机架构的段落。读者可以沿纵向路径追踪数据从 HBM 到片上缓冲区的传输，再横向比较共享该缓冲区的三个计算单元。每个单元内部的箭头给出局部流水顺序。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | 绘图入口 |
|---|---|---|
| 整体架构中的存储访问 | 顶部 HBM 横条跨越五个深色读写接口 | `LAYOUT['hbm']`、`PORTS` |
| LUTLinear engine with global buffer | 紫色引擎横条紧贴浅黄色缓冲区，三组双向箭头表示与下方模块的数据交换 | `LAYOUT['engine']`、`LAYOUT['buffer']`、`wire()` |
| SwiGLU、LayerNorm 特殊函数 | 两个虚线框分别容纳激活与逐元素乘法、RMSNorm 与残差运算 | `UNITS`、`STAGES` |
| Dataflow attention engine | 右侧宽框容纳 RoPE、矩阵运算和 Softmax，外侧折线连接 KV Access | `attention` 和 `data-paths` 分组 |
| Pipelined operations | 纵向单向箭头给出阶段顺序，例如注意力分数计算 → Softmax → 加权求和 | `STAGES`、`wire()` |

## 可迁移改造点 · Adaptation Guide

- 更换存储接口时，编辑 `PORTS` 的边界与标签，同步调整 `draw()` 中对应连线的端点。
- 迁移到新算子时，在 `UNITS` 中确定所属模块，用 `STAGES` 定义各阶段的边界、颜色和标签，并按实际执行顺序调整箭头。
- 调整版式时，用 `LAYOUT` 设置画布、主横条、模块高度和箭头尺寸，用 `PALETTE`、`FONTS` 统一颜色与字体。

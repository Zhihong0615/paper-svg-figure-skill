# 分块预取与算子融合的数据通路图 · Chunked FPGA datapath

**论文 / Source**　*FPGA Acceleration of Fully Homomorphic Encryption with Adaptive Key Switching*，FPL26，图 1。  
**原图注 / Caption**　“Fig. 1. Proposed memory-efficient KLSS datapath on FPGA”  
**复现指标 / Fidelity**　1081 × 1650 px，ink_iou = 0.9800，mae = 2.81。

## 适用原文场景 / When to Use

当论文声称调度方式可以减少片外访存，而读者需要看清“当前计算哪一块、同时预取哪一块、中间结果交给谁”时，可以使用这种纵向数据通路图。本文的两个压力来源是分解后的评估密钥和 limb recovery 产生的大量中间密文 limb。图中保留数据尺寸与消费次序，用来解释目标 FPGA 如何在 43 MB SRAM 的约束下避免中间密文的片外传输。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文或图中的概念 | 视觉编码 | 对应绘图结构 |
|---|---|---|
| 输入密文多项式按 digit 分解 | 一个标有 ℓ + 1 limbs 的桃色宽框分出三条示例支路，省略号表示未画出的 digit | `top_pipeline()`、`LAYOUT['lanes']` |
| iNTT、基转换和 NTT | 各列自上而下读取，转换前后分别标注 α 和 α′，右侧灰签标识运算 | `block()`、`pipeline_rows`、`STAGES` |
| 分解后的评估密钥增加缓冲需求 | 灰色内积区用蓝色叠框呈现分块组织，大括号标出 β 与 β̃ 两个维度 | `inner_product()`、`chunk_rows` |
| 一次处理一个 chunk，同时预取下一块 | 深红虚线圈住当前行，粉紫虚线圈住下一行，行下注明各自用途 | `dashed()`、`PALETTE['active']`、`PALETTE['prefetch']` |
| Limb recovery 增加基转换并产生多个中间 limb | 首块输出延用深红色，成对箭头标出后续 iNTT 和 BConv | `recovery()`、`recovery_lanes` |
| 按消费次序扩展 limb，融合减法相关计算 | 绿色框标出首先扩展的部分，橙框标出逐 limb 扩展的部分，两路灰箭头汇入减号 | `mod_down()`、`PALETTE['first']`、`PALETTE['fusion']` |

## 可迁移改造点 / Adaptation Guide

- **改并行度与数据尺寸**　调整 `LAYOUT` 中的列中心、行位置和框宽，并同步更新 digit 标签、省略号与括号跨度。`block()` 统一维护数学变量、单位和叠框偏移。
- **改调度策略**　在 `inner_product()` 中把虚线框和文字移到实际参与计算或预取的行。用 `recovery()` 和 `mod_down()` 的箭头连接新算法中实际产生和消费数据的节点。
- **改阶段名称与配色**　编辑 `STAGES` 中的名称、纵坐标与底板宽度。新标签需要与原版精确对齐时，在 `TEXT_WIDTHS` 中指定字宽。同一数据类型或调度状态的颜色由 `PALETTE` 统一控制。

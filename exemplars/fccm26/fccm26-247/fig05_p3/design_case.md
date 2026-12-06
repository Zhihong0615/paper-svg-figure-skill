# 分段尾数乘法器与可选对齐支路 · Segmented mantissa multiplier

**论文来源**　*TransDot: An Area-efficient Reconfigurable Floating-Point Unit for Trans-Precision Dot-Product Accumulation with Emerging AI Formats*, FCCM 2026，图 5。

**原图注**　“Fig. 5: TransDot multi-mode multiplier architecture. The red part shows new hardware for dot-product operations compared to an array multiplier. (G: Gate).”

**复现度**　968 × 615 px，ink_iou = 0.9927，mae = 3.57。

## 适用原文场景 · When to Use

当论文声称标量、SIMD 与点积累加模式可以复用同一乘法器时，用此图说明哪些部分积只生成一次、哪些部分和可以关闭，以及点积模式在哪些支路增加了对齐和条件取负。读者可以沿一行部分积追踪到输出，也可以沿同一条位权虚线比较不同行的覆盖范围。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| 两个 24 位尾数各拆成四个 6 位片段 | 左上 A、B 两行共用分段边界，段名与下方乘积下标对应 | `operand_table()` |
| 一次生成八个 12 位和两个 24 位部分积 | 窄灰框表示单段乘积，两个宽灰框表示拼接段乘积。框的位置和跨度对应下方位权刻度 | `PRODUCTS`、`product_array()` |
| 低精度模式选择性关闭部分和 | 淡红色 G 框串接在受控支路上；右上角标明 Format 同时控制 Mux_sel/Gate | `GATES`、`mode-controls` 分组 |
| DPA 模式需要对齐及减法 | 六条红色支路各经过一个右移框和一个条件取负框，然后进入多路选择器 | `DPA_LANES`、`reduction()` |
| 多种模式共用归约通路 | 黑线表示基础数据通路；四个选择器汇入 50 位加法器。蓝色 FP4 幅值输入接到四个选择器 | `output_stage()` |

## 可迁移改造点 · Adaptation Guide

- **更换分段格式**　修改 `operand_table()` 的位宽、段名和边界，并同步调整 `LAYOUT` 的网格起点与间距、`product_array()` 的刻度及 `PRODUCTS` 中各框的范围。
- **更换执行模式**　按受控部分积修改 `GATES`；按新增算子修改 `DPA_LANES` 的坐标及 `reduction()` 的取数位置。选择器的输入高度和最终输出位宽在 `output_stage()` 中调整。
- **调整视觉样式**　由 `PALETTE` 统一设置基本连线、新增支路与独立幅值输入的颜色，由 `FONTS` 设置字体。

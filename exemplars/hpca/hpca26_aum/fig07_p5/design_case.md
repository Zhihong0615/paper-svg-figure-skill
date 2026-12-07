# 跨平台 CPU 周期构成对照图 / 100% stacked horizontal bars

**出处**　*AUM: Unleashing the Efficiency Potential of Shared Processors with Accelerator Units for LLM Serving*，HPCA 2026，图 7。

**原图图注**　“Fig. 7: Comparison of cycle distributions with variable AU usages on evolving platforms. The yellow, gray, blue, and green categories are retiring, bad speculation, frontend bound, and backend bound, respectively.”

**复刻指标**　1081 × 453 px，ink_iou = 0.9813，mae = 2.88。

## 适用原文场景 / When to Use

当段落讨论“执行周期主要花在哪里，以及瓶颈是否随负载或平台变化”时，可将每组周期归一化为 100%。本例先在 GenA 内对照 GEMM、decode 和 prefill，再沿三代平台比较 prefill。底部两行提供传统非 AU 应用的参照。读者可同时观察 AU 工作负载中很窄的前端受限区段，以及占据大部分条宽的后端受限区段。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应实现 |
|---|---|---|
| 同平台、不同 AU 使用场景 | 前三行共享 GenA 前缀，依次标出 GEMM、D、P | `ROWS` 的行名与顺序 |
| 固定 prefill，比较平台演进 | GenA:P、GenB:P、GenC:P 相邻，使用相同横轴 | `draw_row` 将各行权重归一到相同条宽 |
| 传统应用对照 | SPEC:mcf、Google:ads 位于底部，各用四段表示周期分布 | `BASELINE` 和最后两行数据 |
| Retiring、bad speculation、frontend bound、backend bound | 按黄、灰、蓝、绿从左到右排列；AU 行保留原图同色系内的深浅分段 | `PALETTE`、`AU`、`BASELINE` |
| 后端压力突出 | GenA:GEMM 的两个绿色区段分别标为 92 和 3，合计约占 95%；窄小前端区段仍可见 | `ROWS` 分开保存分段宽度与整数标注 |

## 可迁移改造点 / Adaptation Guide

- 在 `ROWS` 中替换行名、标签宽度、类别顺序、分段权重和标注。新图可直接使用周期计数作为权重；本次复刻的权重来自像素测量。用 `None` 隐去窄段文字，保留该段宽度。
- 在 `AU`、`BASELINE` 与 `PALETTE` 中统一定义新类别的次序与颜色。原图注仅解释四个色相；复用深浅分段时，应在新图注中说明各自含义。
- 在 `LAYOUT` 中调整画布、绘图区、条高和刻度间隔，在 `FONTS` 中设置字体。长标签可通过增大左侧留白并移动 `label_x` 容纳。

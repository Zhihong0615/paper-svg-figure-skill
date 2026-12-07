# 总览与门级展开 / Reorder-engine datapath

**来源**　HAP: Efficient Quantization Harnessing Adaptive Precision for DNN Hardware Acceleration，DAC 2026，Fig. 6，p. 5。

**Figure caption**　“Reorder engine datapath example (B = 3, L = 2, R = 4, wsₘₐₓ = 2). (a) Overview; (b) event generation; (c) event matching; (d) dispatch precision retrieving; (e) exception logic; (f) page register associative matching; (g) page address retrieving.”

**复现指标**　1808 × 810 px。ink_iou = 0.9609，mae = 3.82。文字保留为可编辑文本，使用 Lato 与 Liberation Serif。

## 适用原文场景 / When to use

当论文既要说明元数据存在哪里，又要解释调度器如何从多个候选项中选出一个物理地址时，可用一个小规模实例贯穿总览与局部电路。HAP 的多个精度混合窗口并行产生匹配事件。全局选出的精度在某页中可能没有精确对应项，因此图中还需展示页内掩码筛选，以及无匹配时的异常路径。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 精度加载与地址生成 | (a) 两个寄存器页按列对齐有效位、精度、权重地址和激活地址。红色虚框标出示例记录。 | `PAGES`、`overview()`、`stack()` |
| 页内解码与 precision blending | (b) 解码器输出经有效位门控。下方 OR 门将单精度事件组合为窗口事件。 | `event_generation()`、`or_right()` |
| 跨页匹配与两级优先编码 | (c) 同一列汇合两页事件。绿色编码器分别选取各窗口的最高精度，下一级优先选择较小窗口。 | `global_check()`、`LAYOUT["global_lanes"]` |
| 用全局结果找回页内精度 | (d) 三位掩码与页事件逐路相与，再编码得到可调度的页精度。 | `page_precision()`、`gate()` |
| 页满或输入耗尽且无匹配 | (e) 上方编码页异常精度，下方汇合各页的事件后编码全局异常精度。 | `exception_logic()`、`FORMULAS` |
| 调度精度 → 寄存器索引 → 双地址 | (f) Global Match Valid 控制选择器，四路相等比较结合有效位生成索引。(g) 索引驱动地址选择器，输出权重与激活地址。 | `associative_match()`、`page_address()` |

## 可迁移改造点 / Adaptation guide

- **替换示例记录**　按“有效位、精度、权重地址、激活地址”的顺序编辑 `PAGES`，在 `overview()` 中同步移动选中列的虚框。
- **改变并行规模**　用 `LAYOUT` 中的各组 lane 坐标调整通道数量和间距。改变页数、窗口数或寄存器数时，同步更新对应面板的门输入、编码器宽度、掩码和地址选择器。
- **替换信号语义**　`FORMULAS` 将事件符号、下标和上标分开保存。`LABELS` 定义各面板标题及引脚说明。`wire()`、`gate()` 和 `block()` 可复用于新支路。
- **调整样式**　用 `PALETTE` 和 `FONTS` 统一改色换字。七个面板在 SVG 中各有独立命名组，可在矢量编辑器中单独移动。

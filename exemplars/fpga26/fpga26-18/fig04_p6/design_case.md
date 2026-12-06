# 三阶段并行求值流水线 / Parallel evaluation with input bypass

**论文来源 / Source**　FPGA ’26，*SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry*，第 6 页，图 4。

**原图图注 / Caption**　“Figure 4: Rys polynomial calculation unit flexible architecture diagram.”

**复现指标 / Fidelity**　1006 × 384 px，ink_iou = 0.9781，mae = 2.81。

## 适用原文场景 / When to Use

当论文需要解释“哪些计算可以并行，哪些数据必须留到最后使用”时，可采用此图式。SORCERI 中，每个 Horner 展开式的输入均独立于其他展开式的结果。前级因此可以把选中的求值任务分发给多条流水线，末级再结合原始输入完成 Rys 根与权重的计算。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应绘图结构 |
|---|---|---|
| 前级根据 x 选择多项式并计算各自的输入 | 左侧灰框 Pre-Calc，向右分叉 | `pre-calculation`、`polynomial-streams` |
| 系数集中存储，每条流携带输入及系数索引 | 分叉处标注 “x & coefficient index” | `signal-labels` |
| 各展开式独立，求值单元完全展开并流水化，启动间隔为 1 | 上下两块等大的浅黄框，框内重复 Horner 公式和 II=1。纵向省略号表示其余单元 | `horner()`、`FORMULA`、`omitted-units` |
| 末级收集多项式结果，同时接收 x 和 μ | 结果箭头汇入 Post-Calc，底部弧线将原始输入直接送入同一框 | `post-calculation`、`input-forwarding` |
| 输出 Rys 根与权重 | 最右侧单箭头配输出名称 | `output`、`signal-labels` |

## 可迁移改造点 / Adaptation Guide

- **替换内核**　在 `horner()` 中修改内核名称及启动间隔，在 `FORMULA` 中编辑两行公式的符号、下标与横向位置。
- **调整并行度**　用 `LAYOUT["unit_y"]` 设置展示单元的位置，再同步调整 `draw()` 中的箭头端点和省略号。若要表达确切数量，可逐个画出全部单元。
- **修改数据流**　在 `draw()` 的标签列表中写明每条边传递的数据。若末级需要原始输入，用 `LAYOUT["bypass"]` 调整底部弧线。若没有该依赖，删除对应箭头与标签。
- **匹配版式**　修改 `LAYOUT` 中的画布和模块边界，用 `PALETTE` 区分前后处理与重复计算模块，用 `FONTS` 配置文字和公式字体。

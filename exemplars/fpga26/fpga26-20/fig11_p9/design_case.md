# 阶段延迟构成对比 · Paired 100% stacked latency bars

**论文 / Source**　*TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs*，FPGA ’26，第 9 页。

**原图注 / Caption**　Figure 11: TeLLMe LLM Inference Latency Breakdown (Length = 128)

**复现指标 / Fidelity**　1041 × 275 px；ink_iou = 0.9679，mae = 1.66（0–255 RGB）。

## 适用原文场景 / When to use

适用于在同一实验条件下比较多个阶段的耗时构成，并解释主要开销如何随阶段转移的段落。本例固定长度为 128，每条横柱以本阶段总延迟为 100%。读者可直接看出，预填充阶段的最大开销来自 Linear（70%），解码阶段则来自 Weight Loading（59%）。比较阶段的绝对耗时还需要各自的总延迟。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 图中证据 | draw.py 中的编码 |
|---|---|---|
| Prefill 与 Decode 的计算特征不同 | 两个阶段上下排列，共用 0–100% 横轴和每 10% 一条的网格线 | `ROWS` 定义阶段，`draw_axis` 和 `position` 统一比例尺 |
| Prefill 需要大量并行矩阵运算 | 橙色 Linear 占 Prefill 的 70%，在 Decode 中仅占 9% | `COMPONENTS` 的第二项对应每行的第二个占比 |
| Decode 性能受内存带宽限制 | 金色 Weight Loading 从 3% 增至 59%；正文还讨论了 KV cache 访问，图中未单列其占比 | `draw_row` 根据占比计算金色末段的宽度 |
| 注意力与归一化也计入阶段总延迟 | 蓝色 Attention 分别占 18%、31%；灰色 RMSNorm 分别占 9%、1% | `PALETTE` 绑定组件颜色，柱内白字给出窄段的精确值，`draw_legend` 复用相同颜色 |

## 可迁移改造点 / Adaptation guide

1. 替换 `ROWS` 中的阶段名和占比。按 `COMPONENTS` 顺序填入各项，使每行合计为 100。更换算子时同步更新 `COMPONENTS`、`PALETTE` 和 `LAYOUT["legend_x"]`。
2. 新增阶段时，在 `ROWS` 设置横柱顶边、阶段名称锚点和百分数基线；相应调整 `LAYOUT` 中的画布高度、网格下界、刻度与图例纵坐标。
3. 在 `FONTS` 调整标签字号。遇到类似 1% 的窄段，检查居中标签与相邻数字的间距。将 SVG 的 `title` 和论文图注更新为新实验条件。

# 预算递减的分组柱状图 · Grouped bars across pruning budgets

**论文来源**　*ARMOR: Robust and Efficient CNN-Based SAR ATR through Model-Hardware Co-Design*，FPL 2026，图 8。  
**原图图注**　“Fig. 8. Robustness using different saliency functions.”  
**复刻验证**　画布 1404 × 350 px，ink_iou = 0.9391，mae = 3.28。柱高依据原图量取，数值为近似值。

## 适用原文场景 · When to Use

当论文在多个固定计算预算下比较剪枝准则，并用低预算下的性能解释算法选择时，可采用此图。读者可先比较同一预算下的五根柱，再沿同色柱查看鲁棒性随预算减少的变化。本文的关键对比位于最右端，保留 0.11 倍基准 MACs 时，Taylor 的鲁棒性约为 71%，其余方法约为 46%–55%。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 论文概念 | 视觉编码 | Python 中的实现 |
|---|---|---|
| MACs 相对于未剪枝模型归一化 | 横轴从 1.00 递减到 0.11，每种预算占一个等宽组 | `MACS`、`center()` |
| 同一预算下更换显著性函数 | 每组并排五根柱，方法的顺序与图例一致 | `ROBUSTNESS` 的键顺序、`draw_legend()` |
| 剪枝后模型的鲁棒性 | 柱顶对应鲁棒性百分比，横向网格每格 10 个百分点，可见基线为 40% | `y_at()`、`LAYOUT` |
| 一阶 Taylor 在激进剪枝时仍保持优势 | 各组末位的绿色柱代表 Taylor，右端组内的柱顶差距支撑原文结论 | `ROBUSTNESS["Taylor"]`、`PALETTE["Taylor"]` |

## 可迁移改造点 · Adaptation Guide

- 用新论文的预算替换 `MACS`，在 `ROBUSTNESS` 中按相同顺序填入各方法实测值。若预算间距本身具有解释意义，可将 `center()` 改为数值坐标映射。
- 按新数据的范围设置 `LAYOUT` 中的 `minimum`、`tick_step` 和 `grid_step`，使柱顶与刻度共用同一尺度。
- 增减方法时同步调整 `PALETTE`、`bar_width`、`series_pitch`、`LEGEND_KEYS` 与图例外框。更换标题时更新 `draw_chart()` 中的文字与位置；新标题默认使用 `FONTS` 的字距。

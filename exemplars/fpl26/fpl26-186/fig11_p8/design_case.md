# 能耗归因与规模收敛 / Energy breakdown and convergence

**论文来源**　*NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference*，FPL 2026，图 11，第 8 页。

**原图注 / Caption**

> Fig. 11: BERT-Tiny energy analysis across sequence lengths. Left: Energy breakdown by operation. Middle: Energy breakdown by hardware component. Right: Total energy ratio of Azure-Lily over Proposed-1 and Proposed-2.

**复刻指标**　1960 × 637 px，ink_iou = 0.9359，mae = 2.07。柱高和曲线点位依据参考图读数重建。

## 适用原文场景 / When to use

当论文需要解释“为什么优化某个算子能持续降低系统能耗”时，可在同一组负载规模上依次展示算子占比、该算子的硬件成本、端到端能耗比。本例中，序列越长，DIMM 在总能耗中的占比越高，系统能耗比也越接近单独测量 DIMM 时的能耗比。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念或主张 | 图中如何读取 | 源码入口 |
|---|---|---|
| 在五个序列长度下比较两个提案与 Azure-Lily | 左、中图每组三柱依次为 P1、P2、AL，分别用实色、白点、斜纹标识 | `LENGTHS`、`DESIGNS`、`patterns()` |
| DIMM 占主导，AL 的非 DIMM 占比从 35% 降至 12% | 左图柱高固定为 100%。蓝色表示 DIMM；前三组 AL 柱的百分数标出蓝色段以上的份额 | `OPERATION`、`OPERATION_CALLOUTS` |
| 转换电路与 FPGA fabric 解释了 DIMM 能耗差异 | 中图用薄荷绿表示 ACAM/ADC 转换，用桃色表示其余 fabric。以同组 P2 总量为 1，比较各色段的高度及总高度 | `COMPONENT`、`COMPONENT_CALLOUTS` |
| 长序列下，系统能耗比趋近 DIMM 能耗比 | 右图用实线表示系统、虚线表示 DIMM。青色圆点表示 AL/P1，橙色方点表示 AL/P2。水平线标出约 1.4× 和 1.7× | `RATIOS`、`ratio_panel()` |

## 可迁移改造点 / Adaptation guide

- 用新工作负载替换 `LENGTHS`。按相同顺序填写 `OPERATION` 和 `COMPONENT`，每个三元组保存三段的累计上边界。左图最后一项为 100，中图使用论文定义的归一化分母。
- 在 `RATIOS` 填入各序列长度的比值，并同步修改两组柱图标注、`ratio_panel()` 中的参考线及 `legends()` 中的比较对象，使读者能从图例辨认分子和分母。
- 通过 `LAYOUT` 调整面板边界、组距和柱宽。若改变负载数量或能耗比范围，同时调整右图点距、刻度与比例变换。`PALETTE` 和 `FONTS` 控制全图颜色和字号。

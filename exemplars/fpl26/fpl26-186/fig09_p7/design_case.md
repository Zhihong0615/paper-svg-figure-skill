# 断轴能耗柱与等比例面积饼图 · Energy and area breakdown

**论文与图注**　*NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference*，FPL 2026，第 7 页。原图注为 “Fig. 9: Block-level energy and area comparison.”

**复刻范围与精度**　1181 × 916 px，ink_iou = 0.9330，mae = 1.97。目标裁图同时保留了上方 Table IV 的部分行和右侧相邻图的纵轴片段。未标注的能耗分段高度与扇区角度按原图几何还原。

## 适用原文场景 · When to use

当论文将多种硬件配置置于同一操作尺度下比较，并将能耗差距归因于特定电路单元时，可把总量与各单元的贡献并列呈现。本文比较三种 IMC 块执行一次向量矩阵乘法（VMM）的能耗，同时用面积图回答替换 ADC 后，ACAM 占用多少硅面积。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文中的量或主张 | 图中的读法 | Python 入口 |
|---|---|---|
| 每次 VMM 分别消耗 58、110、1573 pJ | 堆叠柱拆出部件贡献，柱顶标总量。断轴保留两根低柱的细节，箭头标出约 27× 和 14× 的总能耗比 | `ENERGY`、`draw_energy` |
| 提案中 ACAM 与 crossbar 面积相近，Azure-Lily 中 ADC 占主导 | 蓝色 crossbar 与绿色 ACAM 在两种提案中分别占 49%/44% 和 51%/46%。Azure-Lily 的粉色 ADC 扇区占 61% | `PIES`、`PALETTE` |
| 三种块的绝对面积分别为 0.047、0.091、0.079 mm² | 圆面积随块面积成比例变化，圆下列出绝对值，可与扇区占比合读 | `AREAS`、`draw_area` |
| ResNet-9、VGG-11 的 FPGA 实现结果 | 裁图顶部按模型分组列出资源用量与 Fmax，横线分隔两组 | `TABLE`、`RESOURCES`、`draw_table` |

## 可迁移改造点 · Adaptation guide

1. 更新 `NAMES` 和 `ENERGY` 中的配置、总能耗和子项能耗。根据数量级调整 `draw_energy` 中的上下轴区间、刻度和倍数标注。
2. 按相同配置顺序填入 `AREAS` 和 `PIES`。每个扇区分别保存几何比例与显示百分数，可复现四舍五入后合计为 99% 的标签。半径按面积的平方根缩放。
3. `PALETTE` 同步控制柱、扇区和图例的配色。`FONTS` 和 `LAYOUT` 控制字体与布局。独立绘制块级比较时，可省略 `draw_table` 和 `draw_margin`，并收紧画布。

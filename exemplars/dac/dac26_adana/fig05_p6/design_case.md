# 整机与子模块的面积构成 / System and subsystem area breakdown

**论文来源**　*Adana: Accelerating Large Language Models via Adaptive Nonuniform Asymmetric Quantization*，DAC 2026，第 6 页。

**原图注**　“Figure 5: Area breakdown of components in the Adana accelerator.”

**复刻指标**　913 × 439 px，ink_iou = 0.9743，mae = 1.92。

## 适用原文场景 / When to use

当硬件实现段落先交代综合方法，再讨论面积主要花在哪里时，可用两张并排的分解饼图连接两个观察尺度。Adana 的左图显示 SRAM 占整机面积的 60.2%，MM 占 29.4%。右图展开 MM，说明 PE 占该引擎面积的 60.7%。两个面板标题分别标明百分比的分母。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码 | 对应代码 |
|---|---|---|
| 加速器的面积构成 | 左图以整机为 100%，用绿、橙、紫三个扇区区分 SRAM、MM、QUANT | `PANELS[0]`、`PALETTE` |
| MM 引擎的内部构成 | 左图的 MM 对应右图标题，右图按引擎内部面积重新归一化，分为 PE、DQ、AT、ACC、DEC | `PANELS[1]`、`Panel.caption` |
| 部件的相对占比与精确读数 | 圆心角表示份额，外圈标注一位小数的百分比。DEC 仅占 0.5%，名称移至窄扇区旁 | `Slice.sweep`、`percent`、`name_pos`、`share_pos` |
| MM 与量化单元采用相同的实现和综合方法 | 这句话交代面积数据的测量背景，两个面板均采用面积份额编码 | `draw_panel()` |

## 可迁移改造点 / Adaptation guide

- 在 `PANELS` 中替换两级部件及标题。用原始面积计算各组的 `sweep = 360 × 部件面积 / 组内总面积`，再将显示用的 `percent` 四舍五入。原图右侧的标注相加为 100.0%，左侧也为 100.0%。
- 用 `Panel.radius` 和 `start_angle` 确定半径与起始方向，用每个 `Slice.center` 控制分离距离。移动 `name_pos` 和 `share_pos` 避开窄扇区的标注冲突。
- 用 `PALETTE` 和 `FONTS` 调整配色与字型。换标题时可将 `caption_origins` 设为空元组以使用自然字距。`LAYOUT` 控制画布、阴影偏移及标题基线。新制图可移除 `preceding-paragraph` 分组，省去本次截图上沿的正文残片。

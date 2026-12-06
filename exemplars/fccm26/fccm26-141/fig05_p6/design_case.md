# 特征汇聚与金字塔分支 · Feature aggregation and pyramid construction

**论文来源**　*Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration*，FCCM 2026，图 5。

**Original caption**

> Fig. 5. Data pre-processing pipeline. Combining ITK modules with custom parallel operations, PeterPan application pre-processes the input volumes to find the most informative sub-volumes. Such a sub-volume is then resized to build the pyramidal levels requested by the end-user. Finally, each pair of reference and floating sub-volumes, once per level, is reshaped into a depth-wise data layout to favour the accelerator processing.

**复刻指标**　1899 × 661 px，ink_iou = 0.9800，mae = 3.44（0–255 色阶）。

## 适用原文场景 · When to Use

当论文需要解释“如何从一对输入体数据中选取信息量高的区域，再为各分辨率准备加速器输入”时，可采用这一布局。左侧并列展示评分依赖哪些特征，中部标出所有层级共用的子体积，右侧逐行展示每层独立执行的变换。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | 对应代码 |
|---|---|---|
| Reference 和 floating 体数据的特征 | Image Reader 分支至两组掩模与梯度；两路掩模又进入 Intersection Mask | `MODULES`、`connectors()` |
| 按用户定义的系数综合特征 | 四条前缀和支路与互信息支路汇入 Score Compute，箭头表达输入依赖 | `PREFIXES`、`score` 与 `mutual-information` |
| 选取信息量高的子体积 | 评分线与读取端的外侧长连线共同进入 Subvolume Extract | `connectors()`、`extract` |
| 同一子体积生成多个金字塔层级 | 提取结果分到多个 Resize 行；前三层给出尺寸，省略号接至一般化的第 N 层 | `LEVELS`、`resize-*` |
| 每层采用适合加速器的深度方向布局 | 每个 Resize 右侧都有同一行的 Flatten With Data Layout | `flatten-*` |
| ITK 与自定义并行模块可组合 | 紫色表示 ITK，绿色表示自定义，双色表示两种实现均可用 | `PALETTE`、`definitions()`、`legend` |

## 可迁移改造点 · Adaptation Guide

- 替换特征时，在 `MODULES` 和 `PREFIXES` 中调整名称、边界与基线，再用 `connectors()` 把新支路接到评分节点。外围长连线可用于区分送入提取器的原始数据与评分。
- 修改金字塔时，在 `LEVELS` 中设置尺寸和行位置，同步调整分支箭头、省略号和末层下标。Resize 与布局转换共用行坐标。
- 改用其他实现类别时，同步更新 `PALETTE`、双色渐变及图例。画布与分栏线由 `LAYOUT` 控制。新增标签默认使用 `FONTS` 排版，`LETTER_LAYOUT` 保存原图标签的字距微调。

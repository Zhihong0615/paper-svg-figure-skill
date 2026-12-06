# 分字段元数据包 · Segmented metadata packet

**来源 / Source**　*Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration*, FCCM 2026, Fig. 2, p. 3.

**原图注 / Caption**　“Fig. 2. Metadata packet for PeterPan. It embodies transformation parameters (𝑇𝑥, 𝑇𝑦, 𝐴𝑛𝑔), the 3D image depth, and other parameters for each AIE core.”

**复刻指标 / Final metrics**　873 × 144 px · ink_iou = 0.9059 · mae = 1.98

## 适用原文场景 / When to Use

当段落描述“PL 在有效载荷之前发送运行时配置，各 AIE 核读取所需字段，再将包转发给下游”时，这种单行分格图能具体展示核所读到的数据。前四格尤其适合呈现尺寸经不同除数换算后的字段值。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| PL 将主机配置组装成一个包 | 圆角外框界定一个包，竖线划分字段 | `draw_frame` |
| 由图像行列数得到的运行时参数 | 前四格依次为 Nrow/16、Ncol/16、Nrow/32、Ncol/32。小号 row、col 与 N 共用基线，水平分数线分隔分子与分母 | `FRACTIONS`、`draw_fraction` |
| 图注提到变换参数和深度，正文还允许应用专用值 | 中间宽格以三个实心点省略其余内容。原图未标明这些参数各自的字段位置 | `LAYOUT["dots"]` |
| 示例包的末尾取值 | 最后两格分别显示 0，原文未说明其用途 | `LAYOUT["zero_centers"]` |

## 可迁移改造点 / Adaptation Guide

- 替换输入尺寸或分块比例时，编辑 `FRACTIONS` 的维度名称、除数及文字位置。用 `FONTS` 统一调整变量、索引和数值的字号。
- 字段数变化时，一并调整 `LAYOUT` 中的画布、外框和分隔线坐标，再将每个分数的横线及标签放入对应格。
- 为省略字段留出足够宽度，或用实际字段值替换三点。若新协议定义尾部字段，在 `zero-fields` 组中替换示例值及位置。

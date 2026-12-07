# 图元参数与渲染流程 · Gaussian parameters and rendering pipeline

**原型**　左侧用参数表拆解单个图元，右侧用同一组彩色图元串联四个渲染阶段。

**来源**　*Neo: Real-Time On-Device 3D Gaussian Splatting with Reuse-and-Update Sorting Acceleration*，ASPLOS 2026，第 3 页。图注为 “Figure 2. Brief overview of 3D Gaussian Splatting.”

**复刻指标**　2137 × 443 px，ink_iou = 0.9371，mae = 3.61。

## 适用原文场景 · When to Use

当论文先定义图元的属性，再解释这些属性如何决定最终像素时，可将两段文字并排画出。本例让读者跟随红色高斯，从均值与协方差描述的三维椭球，一直看到它投影后的覆盖范围，以及它与绿色高斯重叠时形成的颜色。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应绘图函数 |
|---|---|---|
| 均值 μ、协方差 Σ、不透明度 o、球谐系数 sh | 表格逐行连接到中心白点、虚线椭圆边界、渐变内部及 RGB 示例值 | `parameters()` |
| 仅保留视锥内的高斯 | 相机射线界定视野，保留项带有颜色，被剔除项用虚线轮廓和红叉标记 | `culling()` |
| 投影得到二维均值 μ′、协方差 Σ′，并取得视角相关颜色 | 红椭球在倾斜成像平面上缩小，下方四张网格分别显示彩色投影 | `features()`、`tile()` |
| 对重叠的二维高斯按深度排序 | 网格面片错位叠放，遮挡关系显示前后次序，顶部箭头标明深度顺序 | `sorting()` |
| 按深度进行 α 混合，累积像素颜色 | 在同一画框内依次绘制半透明椭圆，重叠区显示混合色 | `rasterization()`、`splat()` |

## 可迁移改造点 · Adaptation Guide

- 在 `parameters()` 的 `rows` 中替换属性、符号与文字位置，并同步移动指向图元的箭头。
- 修改各阶段椭圆的中心、半轴和角度。在 `PALETTE` 中统一设置同一图元的渐变，使它在投影、排序和混合后仍可辨认。
- 调整 `sorting()` 的面片次序时，同步检查 `rasterization()` 的 `layers` 顺序与透明度，使重叠区体现对应的遮挡关系。
- `LAYOUT` 控制画布、表格、输出框及网格分辨率。`captions()` 控制编号与标题，`FONTS` 控制字体。

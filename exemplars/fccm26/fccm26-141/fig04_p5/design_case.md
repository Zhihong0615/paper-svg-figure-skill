# 双金字塔输入与嵌套配准循环 · Paired pyramids with nested registration loops

**Paper source** — *Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration*, FCCM 2026, Fig. 4, p. 5.

**Original caption**

> Fig. 4. Pyramidal 3D image registration application. A software module takes the input 3D images and user parameters, selects an informative sub-volume, and generates the floating/reference pairs for each pyramid level. In parallel, the accelerator is initialized and exposed through a C++ handler for runtime reconfiguration. Registration then proceeds from coarse to fine across the pyramid levels to estimate the final transform, which is finally applied to correct the full floating 3D image.

**Replica fidelity** — 1962 × 595 px，保留参考截图的上缘裁切。最终 ink_iou 为 **0.9828**，mae 为 **3.38**（RGB 通道取值 0–255）。

## 适用原文场景 · When to Use

当方法段同时描述数据准备、硬件初始化和多分辨率迭代时，可用此图说明三者如何衔接。特别适合解释两种迭代尺度：在单个分辨率上反复计算变换并评估对齐质量，再将所得参数传给更细一级。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图组件 |
|---|---|---|
| 浮动体数据 F 与参考体数据 R | 重叠切片表示三维输入，彩色与线描心脏区分两路角色 | `images()`、`heart()` |
| 子体积选择和多尺度配对 | 输入与用户参数汇入橙色软件框；两组递减的立体块分别表示浮动与参考金字塔 | `preprocessing`、`pyramid()` |
| 并行初始化 FPGA | 上方虚线框收纳写入位流、创建内核、设置参数和分配缓冲区四步 | `boundaries()`、`NODES` |
| 单层配准重复更新参数 | Optimizer → TX → MI → Optimizer 构成内环；双风扇板卡标出加速计算 | `ROUTES`、`accelerator()` |
| 粗层估计为细层提供初值 | Last Level? 的 No 分支返回 Update Level；参数存储节点与 Read / Write 箭头说明跨层传递 | `last-level`、`computed-memory`、`update-level` |
| 最终变换校正完整浮动图像 | Final Tx 向下连接彩色切片 F′，与左侧 F 的姿态形成对照 | `final-transform`、`registered-output` |

## 可迁移改造点 · Adaptation Guide

- 更换成像模态时，修改 `heart()` 的图形，保留 `images()` 的切片堆叠和输入、输出姿态关系。
- 更换尺度数时，调整两次 `pyramid()` 调用中的块尺寸和省略号位置；两路相同层级保持对齐。
- 更换硬件或收敛条件时，在 `NODES` 修改节点框，在 `ROUTES` 修改有向折线路径，在 `LABELS` 更新文字、基线和字距。箭头末点对应目标框的入口。
- 通过 `PALETTE`、`FONTS` 和 `LAYOUT` 调整配色、字族、画布及裁切范围。运行 `python3 draw.py` 重新生成 SVG。

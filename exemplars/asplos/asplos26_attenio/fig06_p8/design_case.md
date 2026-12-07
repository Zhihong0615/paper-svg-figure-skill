# 存储层级与计算数据通路 · Accelerator architecture overview

**论文**　*I/O Analysis is All You Need: An I/O Analysis for Long-Sequence Attention*，ASPLOS 2026，第 8 页。  
**图注**　“Figure 6. Overview of AttenIO.”  
**复刻精度**　689 × 337 px，ink_iou = 0.9966，mae = 1.46。

## 适用原文场景 · When to Use

当段落从算法的数据流转向硬件实现，需要解释数据存在哪里、由谁调度、由哪些单元协同计算时，可采用此图式。AttenIO 以长序列精确自注意力为例，读者可沿箭头从片外存储追踪到片上缓存与计算阵列。正文描述的三级通信与计算重叠依赖运行时调度，架构图只呈现实现它的部件和通路。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | draw.py 中的位置 |
|---|---|---|
| I/O 最优数据流旨在减少片外访问 | 顶部蓝色长框与下方黄色缓存框通过双向箭头相连 | `off-chip-memory`、`on-chip-cache`、`memory-cache` |
| 控制器协调搬运与计算 | 右侧橙框以短箭头指向缓存，以折线箭头指向阵列 | `controller-cache`、`controller-array` |
| KV 缓冲区交替保存一个 K 块或 V 块 | 白色小框位于缓存下方，连接形成 Cache → KV Buffer → PE Array 的路径 | `cache-buffer`、`buffer-array` |
| PE 阵列执行矩阵运算及 softmax 通用算术 | 底部灰色矩形与上方缓存双向相连 | `pe-array`、`cache-array` |
| EXP 单元计算指数，与 PE 阵列流水协作 | 两个计算块同色、等高、并排，以水平双向箭头连接 | `exp-unit`、`array-exp` |

## 可迁移改造点 · Adaptation Guide

- 在 `BLOCKS` 中修改部件名称、边界坐标、圆角、描边和标签基线。多行标签可参考 KV Buffer，每行保留为独立的可编辑文本。
- 按新架构修改 `LINKS` 的源点、折点与终点。终点决定箭头方向，双向标记为 `True` 时源端也有箭头。移动模块后同步更新相邻连线端点。
- 用 `PALETTE` 统一设置存储、控制与计算模块的颜色，用 `FONTS` 设置字体。画布尺寸、连线粗细与箭头尺寸集中在 `LAYOUT`。

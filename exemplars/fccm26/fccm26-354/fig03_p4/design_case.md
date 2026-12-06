# 双入口工具链接入图 · Two-entry toolchain integration

**论文 / Source**　*The Optimal, The Fast, and The Hybrid: Automatic Placement and Routing for AIE Arrays*，FCCM 2026，Fig. 3。

**图注 / Caption**　“Our PnR toolchain and its integration within the AMD open-source IRON implementation flow for AIE arrays in NPU devices.”

**复现指标 / Fidelity**　1022 × 449 px，ink_iou = 0.9618，mae = 1.83。

## 适用原文场景 / When to Use

当段落需要说明“新算法可以在哪一步接管现有工具链、接收何种表示、又从哪里交回结果”时，可采用此图式。本文允许从前端内部数据结构或已含布局的 MLIR 接入；后一种入口仍会重新求解布局。两个接入箭头汇入同一框架，体现两种入口共用一套优化流程。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| IRON 从 Python 描述进入布局、路由与代码生成 | 上层四个橙色圆角框由黑箭头串联，左端是 App .py 文件 | `STAGES`、`FILES` |
| 获取前端内部数据，或读取含布局的 MLIR | 红箭头从 Frontend 后分支，绿箭头从 AMD Placer 后分支，均指向蓝框 | `data-flow` 组、`PALETTE` |
| 根据架构描述建模，依次生成网表、布局和路由 | Arch. Spec. 接入第一个白框，三个白框共用蓝色框架边界 | `PNR_STAGES`、`LAYOUT["framework"]` |
| 各阶段产生的中间表示 | 灰色折角文件通过细虚线关联到交接处。P 表示布局，P&R 表示布局与路由 | `document()`、`ir-references` 组 |
| 将优化结果交回 AMD 编译链，生成 NPU 可用文件 | 蓝框右侧折线向上返回 MLIR-AIE，主线再经 Peano 和 .elf/.bin 到达粉色 NPU 方框 | `arrow()`、`target-device` 组 |

## 可迁移改造点 / Adaptation Guide

- 在 `STAGES` 中替换主链阶段、坐标和尺寸，在 `PNR_STAGES` 中设置子流程。相应更新 `build()` 中的标签偏移与箭头端点，使分支起点准确表示接管位置。
- 在 `FILES` 中更换文件类型和位置，随之移动 `ir-references` 中的虚线端点。用文件符号标注交接数据，用带箭头实线表达处理顺序。
- 通过 `LAYOUT` 调整画布与容器，通过 `PALETTE` 和 `FONTS` 调整色彩与字号。更换目标硬件时，同步更新 `target-device` 与 `wordmark()`。

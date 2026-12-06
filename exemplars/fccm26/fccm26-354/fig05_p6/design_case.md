# 受限邻域中的联合重放置 · Neighborhood-constrained placement update

**来源 / Source**　*The Optimal, The Fast, and The Hybrid: Automatic Placement and Routing for AIE Arrays*, FCCM 2026, Fig. 5.

**原图图注 / Caption**

> Fig. 5. Example of the LSMO algorithm. Logical cores L1, L2, and L3 are initially placed at physical cores B4, E2, and G4, respectively. The dashed bounding box around each logical core denotes its neighborhood region which constrains the MILP oracle solution space. Dashed arrows indicate the next placement returned by the oracle. Nets are omitted for simplicity.

**复刻验证 / Final metrics**　571 × 385 px · ink_iou = 0.8916 · mae = 0.81（RGB 通道值范围 0–255）。

## 适用原文场景 / When to Use

当段落解释算法如何在规则阵列上限制每个对象的可移动范围，再联合求出下一次布局时，可把当前位置、允许范围和更新方向叠在同一张格网上。原文的 LSMO 每轮调用一次混合整数线性规划（MILP）求解器，三支箭头共同表示这次调用返回的布局。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 代码入口 |
|---|---|---|
| 可寻址的 AIE 物理核 | 灰色点线划分 8 列 × 5 行，列 A–H 从左向右，行 1–5 从下向上 | `draw_grid()`、`site()` |
| 当前放置 π | 蓝、红、绿方块分别把 L1、L2、L3 放在 B4、E2、G4 | `CORES`、`draw_core()` |
| 每个核的邻域 R(l, π) | 同色虚线框各圈出 3 × 3 个候选位置，重叠部分仍显示底层格网 | `draw_neighborhood()` |
| Oracle 返回的联合放置 | 同色虚线箭头分别指向 C3、E3、F3。箭头表示核的移动，连线网络依图注省略 | `CORES` 的目标格、`draw_core()` |
| 一轮 LSMO 的三个步骤 | 圈号对应正文顺序：① 计算邻域，② 调用受限的联合布局布线 MILP，③ 更新布局，若优于历史最优则记录 | `STEPS`、SVG 组 `algorithm-steps` |

## 可迁移改造点 / Adaptation Guide

- **更换阵列**　编辑 `LAYOUT` 中的 `columns`、`rows` 和 `pitch`，同步调整画布宽高与边距。`site()` 将物理地址换算为格心。
- **替换算例**　在 `CORES` 中为每个核填写名称、颜色键、起点、终点和邻域半径。半径 1 生成边长为三格的正方形。若新算例在阵列边缘截断邻域，可在 `draw_neighborhood()` 中将边界限制到格网范围。
- **调整标注**　用 `STEPS` 安排圈号的位置，用 `ARROW_ADJUSTMENTS` 微调箭头端点及其与方块的间隙。`PALETTE` 和 `FONTS` 分别控制配色与字族。

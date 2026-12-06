# 遍历顺序对照图 · Traversal-order comparison

**来源 / Source**　*ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA*，FCCM 2026，图 6，第 5 页。

**原图图注 / Caption**　“Figure 6: Data access misalignment between the token-major input stream and the channel-major traversal of the associative scan.”

**复刻指标 / Fidelity**　746 × 308 px，ink_iou = 0.9421，mae = 2.10（RGB 通道范围 0–255）。

## 适用原文场景 (When to Use)

当上游生成与下游计算访问同一张量，却沿不同维度连续取数时，可用一对同向坐标网格解释冲突。本文的输入流逐 token 到达，关联扫描逐 channel 计算。读者沿两幅图中的箭头即可看出，为何在 FPGA 上衔接两阶段需要片上转置缓冲，并带来额外的 BRAM 和控制开销。

## 原文语义 → 视觉元素映射表 (Text-to-Visual Mapping)

| 原文概念 | 视觉编码 | 对应实现 |
|---|---|---|
| 同一 token × channel 数据域 | 两个 6 × 6 网格，横轴均为 channel，纵轴均为 token | 两次调用 `panel()`，共享 `LAYOUT["y_rules"]` |
| Token-major input stream | 左图每条橙色实线沿同一 token 横向经过各 channel，虚线折回下一行起点 | `generation` 面板，`row` 方向 |
| Channel-major associative scan | 右图每条蓝色实线沿同一 channel 向下经过各 token，虚线返回下一列顶端 | `scan` 面板，`column` 方向 |
| Data access misalignment | 绿色双向箭头位于两种遍历顺序之间，上下两行文字共同标明 “Access Pattern Mismatch” | `mismatch` 图组与 `LABELS["mismatch"]` |

## 可迁移改造点 (Adaptation Guide)

- 在 `LAYOUT["panels"]` 设置列边界、遍历线中心与方向，在 `y_rules` 设置行边界。横向遍历时每行放一个中心，纵向遍历时每列放一个中心。
- 在 `LABELS` 替换维度、阶段名及中心说明，调整基线起点和旋转角。新增文字默认自动排字。`TYPE_SETTINGS` 可指定字号、宽度及逐字位置。
- 在 `PALETTE` 调整两条路径的颜色。保留实线表示连续访问、虚线表示转入下一行或列的约定，读者即可沿箭头复原访问顺序。

# 双曲线倍率标注图 · Paired latency curves with ratio annotations

**论文 / Source**　*L²C²: Enhancing Large-scale Chiplets for Agent Long-Context LLM Inference with Sparse and Distributed Attention*，ICCAD 2026，第 7 页，§6.3.1。  
**原图图注 / Caption**　“Figure 12: Memory access saving of Split-Comm.”  
**复现 / Fidelity**　970 × 416 px，ink_iou = 0.9283，mae = 1.83。

## 适用原文场景 / When to Use

当段落既要说明两种方法的延迟如何随输入规模变化，又要指出收益在哪个区间达到峰值时，可将两条延迟曲线与逐点倍率画在同一坐标系中。本例固定 P = 512k，在接近典型 partial-prefill 长度的 N = 256 处读出最大收益 5.49×，再沿曲线追踪收益如何回落。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念或结论 | 图中编码 | Python 实现 |
|---|---|---|
| N 从 16 增至 128k | 横轴按倍增量排布。64k 到 128k 的距离是 16 到 64 的一半 | `SAMPLES`、`x_position()` |
| 同一 N 下的 KV cache 访问延迟 | 共享对数纵轴，蓝色为 Split-Comm，橙色为 Ring。圆点表示评测位置，虚线连接相邻结果 | `SERIES`、`plot_series()`、`legend()` |
| N = 16 时 KV 选择重叠较少，随后复用机会增加 | 红色双向箭头连接同一 N 的两点。倍率从 1.83× 升至 4.18×，在 256 处达到 5.49× | `SAMPLES` 中的倍率、`annotations()` |
| 超过 4k 后，片上 SRAM 容量迫使 Q 和 KV 分块，两种实现趋同 | 两条曲线逐渐重合。16k 标为 1.09×，64k 和 128k 均标为 1.00× | 末三个采样点与倍率标注 |

## 可迁移改造点 / Adaptation Guide

- **换数据**　修改 `SAMPLES` 中的输入长度、刻度、两条曲线的纵坐标与倍率。原图没有数值纵刻度，本例保存从图中测得的像素高度。绘制新实验时，将延迟用统一的对数变换映射到画框高度，并用原始 Ring 延迟除以 Split-Comm 延迟计算倍率。
- **换版式**　用 `LAYOUT` 调整画框、每倍增量的横向间距和图例位置。更换采样点时清空 `grid_x`，网格线会按 `x_position()` 对齐。在 `annotations()` 中调整倍率文字的位置以避开曲线。
- **换方法与风格**　用 `SERIES` 更新方法名和列索引，用 `PALETTE`、`FONTS` 更新配色和字号，在 `axes()` 修改轴标题。

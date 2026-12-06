# 通道路由概率分解与叠加 · Per-net and aggregate channel usage

**论文来源 / Source** — *The Optimal, The Fast, and The Hybrid: Automatic Placement and Routing for AIE Arrays*, FCCM 2026, Fig. 4, p. 6.

**原图图注 / Caption** — “Fig. 4. Example of the channel usage probability distributions for each net and the combination of all nets.”

**复现指标** — 1006 × 586 px，ink_iou = 0.9463，mae = 1.14（RGB 取值 0–255）。

## 适用原文场景 · When to Use

当论文从“单条连接会经过哪些通道”推导到“多条连接会在哪里竞争资源”时，可采用此布局。左侧四图让读者按起终点追踪各 net 的贡献，右侧同坐标图揭示多个分布叠加后的热点。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| AIE 阵列与 NoC 通道段 | A–K 列、1–11 行定位 tile，相邻交点之间的短矩形代表通道段 | `LAYOUT` 确定间距，`panel()` 绘制矩形 |
| net 的起终点限定布线包围盒 | 小图标题给出端点对，着色范围随端点变化 | `NETS`、`grid_point()` |
| 包围盒内所有最短路径等概率 | 经过某段的路径越多，矩形越接近橙色；单网图以各自峰值归一化 | `distribution()` 将经过该边的路径数除以总路径数，`channel_color()` 映射颜色 |
| 各 net 使用概率之和即通道的期望使用数 | 右侧合成图逐段相加，色条给出合成图的数值尺度 | `total.update(usage)` 按边累计，`legend()` 采用合成峰值 |

## 可迁移改造点 · Adaptation Guide

- **更换布线实例**：编辑 `NETS` 的端点对。改变 net 数量时，同步调整 `LAYOUT["plots"]`，为每个 net 和最后的合成图各提供一个位置。
- **更换阵列和版式**：调整 `rows`、`columns`、`dy`、各面板的列间距以及画布和色条尺寸。`channel_width` 控制通道宽度占网格间距的比例。
- **迁移概率模型**：若路径有优先级或链路受阻，可替换 `distribution()`，保持输出为“无向边 → 使用概率”的映射。逐边求和及面板绘制可以复用。
- **匹配出版样式**：通过 `PALETTE` 改变色阶、网格与边框，通过 `FONTS` 调整字体和字号。

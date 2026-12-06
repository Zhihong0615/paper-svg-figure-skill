# 基准曲线与逐级近似 · Reference curve with successive approximations

**论文来源 / Source**　*SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry*，FPGA ’26，图 1，第 2 页。

**原图注 / Caption**　“Figure 1: 1𝑠 Slater-type orbital (STO) of a hydrogen atom (solid black line) is more accurately represented by contracted Gaussian-type orbitals (STO-𝑛G) of higher contraction 𝑛.”

**复刻指标 / Fidelity**　983 × 480 px，ink_iou = 0.9368，mae = 0.83。98.10% 的像素各通道误差均在 15 以内。

## 适用原文场景 / When to use

当段落主张“增加展开项数可提高近似精度”，且读者需要看清误差集中在哪里时，可将基准与各阶近似画在同一坐标系中。本图中，四条高斯近似曲线在原点都有圆滑的峰顶，随着收缩度增加，峰高逐步接近黑色 1s 轨道的尖峰。在两翼，曲线大多重合。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码 | 对应 Python 实现 |
|---|---|---|
| 氢原子 1s STO | 粗黑实线给出关于原点对称、按指数衰减的参照形状 | `profile("sto", r)`、`stroke()` |
| Primitive GTO，STO-1G | 紫色短虚线表示单个高斯函数，中心峰最低 | `GAUSSIANS["1g"]`、`DASHES["1g"]` |
| Contracted GTO，STO-2G 至 STO-4G | 绿、蓝、红三条曲线分别叠加 2、3、4 个高斯项，各用不同虚线节奏 | `GAUSSIANS`、`PALETTE`、`DASHES` |
| 更高收缩度提高表示精度 | 共用横轴和振幅比例，以灰色中心线对齐各峰，直接比较中心高度和两翼轮廓 | `LAYOUT`、`axes()`、`curves()` |
| 收缩度 𝑛 | 图例从上至下列出基准及递增的 𝑛 值，线样与曲线共用样式 | `legend()`、`stroke()` |

## 可迁移改造点 / Adaptation guide

- 更换轨道或参考解时，在 `profile()` 中同步更新函数与导数。导数决定三次 Bézier 段的切向。当前 `GAUSSIANS` 系数由已发表曲线拟合而得。
- 调整收缩阶数时，更新 `GAUSSIANS` 的指数和振幅、`DASHES` 的显示顺序及 `PALETTE` 的对应颜色，再核对 `legend()` 的标签。
- 改变坐标范围或版式时，调整 `LAYOUT` 中的原点、单位长度、振幅比例与图例行距，并同步修改 `axes()` 的刻度和单位。字体与字号由 `FONTS` 控制。

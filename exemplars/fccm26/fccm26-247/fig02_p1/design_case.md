# 并列流水线微架构对照 · Side-by-side datapath comparison

**论文来源**　FCCM 2026，*TransDot: An Area-efficient Reconfigurable Floating-Point Unit for Trans-Precision Dot-Product Accumulation with Emerging AI Formats*，图 2。

**原图图注**　“Fig. 2: FPnew FMA SIMD slice and TransDot microarchitecture.”

**复现指标**　1083 × 854 px，ink_iou = 0.9891，mae = 3.60。逐像素比较中，92.99% 的像素在每个 RGB 通道上的误差均不超过 15。

## 适用原文场景 · When to use

当论文用“硬件资源如何组织”解释多精度计算能力时，可并列绘制两个从输入到输出的数据通路。本文的比较需要读者看清两件事：FPnew 在各 SIMD lane 中重复部署了哪些运算级，以及 TransDot 将哪些运算合并到共享通路、在哪一级加入点积累加（DPA）支持。相同功能沿用同一颜色，使读者能跨面板逐级对应。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文概念 | 图中编码 | 对应源码 |
|---|---|---|
| FPnew 支持 FP32、FP16、FP8 的标量与 SIMD 运算 | 左侧由 Vector Disassembly 分发操作数，四条 lane 标出 32、16、8、8 位，底部重新组装结果 | `fpnew()`、`LANES`、`lane()` |
| FMA 同时计算尾数乘积与 C 的指数对齐量 | 浅蓝指数通路与蓝色乘法器左右相邻，向下连接橙色对齐移位与加法级 | `lane()` 的 arithmetic 分支、`STAGES` |
| TransDot 在多种精度下复用算术和逻辑单元 | 右侧将输入处理、分类、对齐加法、规格化与输出处理画成单列共享级；同色块对应左侧各 lane 的功能 | `transdot()` 的 `rows`、`PALETTE` |
| 显式支持跨精度点积累加 | 紫色 FP4 DP2 块与指数通路并列；另一紫色 Dot-product Shift & Add 块位于多模式尾数乘法器内部 | `transdot()` 的 exp-and-dot 与 mantissa 分支 |
| 配置与流水时序 | 顶部蓝线传入格式、操作与模式；带折角的绿色 Pipe Regs 标出寄存器边界 | `ports()`、`arrow()`、`register()` |

## 可迁移改造点 · Adaptation guide

- **改变并行度或精度组合**时，修改 `LANES` 中的边界、算术块分界与操作数位置，并同步调整 `lane()` 中按 lane 索引的位宽、乘法器标注和输出位置，以及 `main()` 的面板说明。
- **比较新的共享策略**时，在 `STAGES` 与 `transdot()` 的 `rows` 中调整级名称、上下边界和文字基线。需要强调复用单元时，沿用两侧相同的功能色，并在相应父块内加入子块。
- **调整版式**时，画布与线宽由 `LAYOUT` 控制，文字尺度由 `FONTS` 控制，模块填色由 `PALETTE` 控制。组标识如 `lane-0-arithmetic`、`shared-mantissa` 可用于直接选择和编辑 SVG 中的组件。

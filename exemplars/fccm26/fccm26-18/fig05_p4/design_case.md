# 双阶段吞吐量对比图 / Paired-stage throughput curves

**论文来源**　*LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs*, FCCM 2026, Fig. 5, p. 4.

**原图注 / Caption**

> Fig. 5. Normalized throughputs of the prefill and decode stage for Qwen 3 1.7B on AMD V80 FPGA with various quantization schemes. Activation- weight VQ can achieve superior performance than other schemes in both prefill and decode. FP8/FP16 are not natively supported by DSPs on V80 and require online conversion to FP32 or custom compute logics [8], [31], [49].

**复刻验证**　1034 × 508 px，ink_iou = 0.8862，mae = 2.30。曲线数值根据原图标记位置估读，重叠处存在近似。

## 适用原文场景 / When to Use

当论文同时讨论「序列变长后吞吐量如何变化」和「同一量化方法在 prefill、decode 两阶段的表现」时，可用成对曲线承载这两层比较。本例中，橙色 prefill 曲线在中等长度附近达到峰值，随后下降；同色 decode 曲线在长序列端上升。读者可沿曲线读趋势，也可在同一序列长度处纵向比较各方案。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中的读法 | 对应代码 |
|---|---|---|
| Qwen 3 1.7B 在 AMD V80 上的序列长度扫描 | 横轴从 16 到 8192，每翻倍前进一个等距刻度 | `LENGTHS`, `x_position()` |
| 不同计算方案的吞吐量横跨多个数量级 | 纵轴标注 GFLOPS，每个主刻度代表十倍变化 | `y_position()`, `axes()` |
| 七种量化或数值格式，包含查表和算术两种 Weight VQ | 每种方案对应一种颜色，图例内两行相邻 | `SERIES`, `PALETTE`, `legend()` |
| 同一方案的 prefill 与 decode | 实线配圆点表示 prefill，虚线配方块表示 decode | `trace()` |
| 论文强调激活与权重联合量化在两阶段的吞吐量优势 | 饱和橙色突出两条曲线，图例方框和两根箭头将它们关联起来 | `paint()`, `annotations()` |

## 可迁移改造点 / Adaptation Guide

- **替换实验数据**　在 `SERIES` 中填写方法名及两组吞吐量，让两组数值与 `LENGTHS` 一一对应。对数轴要求输入为正数。
- **改变实验范围**　调整 `LAYOUT` 的 `first_x`、`octave`、`log_origin`、`decade` 及绘图区边界。在新图中可用 `x_position()` 生成 `grid_centers`，并按新量程修改 `axes()` 的主刻度范围和单位。
- **改变强调对象**　在 `PALETTE` 和 `paint()` 中指定强调色与对照组透明度。在 `annotations()` 中移动方框和箭头端点，使它们对应新方法的图例行和实测曲线。
- **适配版面**　根据方法数量调整 `LAYOUT` 中的图例尺寸与行距，通过 `FONTS` 统一修改字号。

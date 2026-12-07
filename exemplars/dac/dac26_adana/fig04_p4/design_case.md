# 分块计算阵列与局部电路放大图 · Tiled accelerator with circuit insets

**论文**　*Adana: Accelerating Large Language Models via Adaptive Nonuniform Asymmetric Quantization*，DAC 2026，图 4。

**原图注**　“Figure 4: Overview of the Adana accelerator, consisting of on-chip SRAM buffers, an MM engine, and a QUANT engine.”

**复现指标**　画布 2210 × 632 px。Ink IoU **0.9759**，MAE **4.03**，93.84% 的像素在每个 RGB 通道上的误差均不超过 15。文字采用可编辑的 Lato 字体近似原图手写字形。

## 适用原文场景 · When to use

当架构段落同时交代操作数从哪里进入、哪些值驻留在阵列中、数据怎样分组运算时，可用阵列的位置与连线承载这三层信息。Adana 的左矩阵经行解码器分发，右矩阵自上而下流入。行列交点处的 PE 因而同时说明了局部存储和逐行乘法。需要解释单元内部实现时，用虚线将该单元连接到电路放大图。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| 片上 SRAM 缓冲两个操作数 | 灰色 Buf 横条位于阵列上方，纵条位于左侧。箭头给出各自的读取方向 | `main_array()`、`tile()` |
| 左矩阵解码后分发到各 tile，右矩阵从上方流入 | 每行入口设置 DEC，每个可见列的顶端也设置 DEC。两路数据在 PE 交汇 | `tile()`、`decode_detail()` |
| 每个 tile 有 16 列，同一行存放同组值 | 两段重复阵列各自标出第 1、2、16 列，中间用省略号压缩。底部纵向省略号表示还有更多行 | `LAYOUT`、`tile()`、`dots()` |
| 分组乘法和结果汇合 | 紫色放大图展开单个乘法单元。行末 AT 对应桃色加法树；DQ 对应粉色乘法电路，接收金色缩放因子线路，结果沿蓝线进入 ACC | `multiplier_detail()`、`tree_detail()`、`dq_detail()` |
| 激活先经 QUANT 转为低位宽 Adana 值 | 右侧 QUANT Engine 紧邻 Buf 与 DDR。绿色放大图把一个 Quant 单元展开为 Stage 0 和 Stage 1 | `memory()`、`quant_detail()` |

## 可迁移改造点 · Adaptation guide

- **改变分组粒度**时，同步修改 `tile()` 的末列编号和省略位置。例如将 16 改为 32，可保留三列示例，在同样的版面中表达更大的组。
- **改变阵列布局**时，调整 `LAYOUT` 的 `tile_origins`、`rows`、`pitch` 与单元边界。随后在 `main_array()` 中移动引擎边框、跨 tile 连线和缩放因子线，并更新放大图的虚线端点。
- **替换运算单元**时，保留阵列中的模块与对应放大图之间的关系，在相应的 detail 函数中用 `operator()`、`register()` 和 `trace()` 重组内部电路。`PALETTE` 控制功能色，`FONTS` 与 `LABEL_METRICS` 控制字形和光学对齐。

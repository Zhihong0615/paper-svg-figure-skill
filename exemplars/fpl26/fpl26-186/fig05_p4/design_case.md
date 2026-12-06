# 算法数据流与硬件映射 · Algorithm-to-hardware mapping

**来源 / Source**　*NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference*，FPL 2026，图 5。

**图注 / Caption**　“Mapping strategy for Attention computation using the proposed IMC-based FPGA.”

**复现指标**　1077 × 669 px，ink IoU 为 **0.9968**，RGB MAE 为 **3.28**（0–255）。各通道误差均不超过 15 的像素占 **94.67%**。

## 适用原文场景 / When to Use

当论文既要交代一个 Attention head 的张量依赖，又要解释每一步怎样落到 FPGA 资源上时，可采用这种总览加局部展开的结构。左侧总览保留了 V 绕过 Softmax 直接进入 DIMM2 的路径。读者可沿右侧和底部的同名阶段继续追踪 log、exp、加减与求和操作。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应绘图代码 |
|---|---|---|
| 同一 X 生成 Q、K、V 三个投影 | 三条箭头通向权重框，虚线将 Q 框连到上方的投影示例 | `attention()`、`PROJECTIONS` |
| Crossbar 做线性投影，ACAM 配成 log 模式 | 同一个圆角外壳内并排放置蓝色权重和棕色 log 单元，右下角图例解释颜色 | `imc()`、`legend()` |
| DIMM1 将对数域乘法映射为 CLB 加法，再累计各项 | 两个对数输入汇入灰色 ⊕，接 I/exp 模块与求和符号，输出绿色 M | `dimm1()`、`operator()` |
| Softmax 需要指数和 E，同时保留原分数 | 上支路求 E 后取 log，下支路保留分数，两路在减号处汇合，红色等式解释结果 | `softmax()`、`log_term()` |
| DIMM2 合并归一化分数与 V | 底部加法、exp 和求和依次连接，绿色 S 与总览末端同名，红式标明整体运算 | `dimm2()`、`arrow()` |

## 可迁移改造点 / Adaptation Guide

- 修改 `PROJECTIONS` 和 `attention()` 内的 `routes`，让总览反映新算子的分支、汇合及旁路。
- 用 `imc()` 的 `mode` 指定对应 ACAM 功能。更换硬件类型时，同步更新 `PALETTE` 中的硬件颜色和 `legend()` 中的名称。
- 在 `dimm1()`、`softmax()`、`dimm2()` 中替换局部公式与连线，并保持总览和细节图之间的信号名一致。
- `LAYOUT` 控制画布与分区外框，`FONTS` 控制字体。调整外框尺寸后，同步调整对应函数中的内容坐标。

# 布局布线后的实现摘要 / Post-route implementation summary

**来源 / Source**　*ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA*，FCCM 2026，第 7 页。参考裁图将 Table V 的实现指标与 Figure 10 的器件布局上下排列。

**原图图注 / Caption**　“Figure 10: Physical floorplan of the implementation on ZCU102 FPGA after place-and-route.”

**复现指标 / Fidelity**　1061 × 1197 px，ink IoU **0.9879**，MAE **13.66**（RGB 0–255）。表中数据逐项转录。布局纹理按模块空间分布生成，单个矩形的位置不能用作实际布线坐标。

## 适用原文场景 / When to use

当实现结果段落同时讨论“是否满足时序、哪类资源最紧张”和“各计算模块落在芯片的什么位置”时，可用上表回答定量问题，用下图解释空间分布。ViM-Q 的典型例子是设计达到 350 MHz，而用于缓存权重和中间状态的 Block RAM 占用率达到 80.81%。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文语义 | 视觉编码及阅读方式 | 生成位置 |
| --- | --- | --- |
| 布局布线后在 350 MHz 收敛 | Timing 两行并列给出频率与 0.040 ns 最差负时序裕量 | `ROWS`、`table()` |
| Block RAM 占用最高，逻辑与 DSP 仍有余量 | Resources 的数量与百分比对齐，可直接比较 Block RAM 的 80.81%、逻辑 LUT 的 44.41%、FF 的 50.58% 和 DSP 的 54.64% | `ROWS` |
| 总功耗约为 12.77 W | Power 分行列出动态 11.96 W 与静态 0.81 W，两项相加得到总量 | `ROWS` |
| ViM-Q 模块映射到 ZCU102 | 黑底器件总览中，蓝色对应 Patch Embedding，绿色对应 Linear Engine，品红色对应 Selective SSM；同色文字与白色引线定位模块 | `PALETTE`、`LABELS`、`site_array()` |
| 观察局部计算与缓存结构 | 两个白色虚线框连接右侧局部图；各自的图例区分量化、状态更新、局部缓冲和 FIFO 等功能 | `annotations()`、`LEGENDS` |

## 可迁移改造点 / Adaptation guide

- **替换实验数据**　编辑 `ROWS` 的指标名、数值、百分比与基线位置；用 `WORD_X`、`VALUE_X` 调整各词的横坐标。类别和分隔线位于 `table()`。
- **更换器件与布局**　调整 `LAYOUT` 和 `die_grid()` 的器件边界与时钟区域。若有真实放置数据，可在 `site_array()` 中按实例坐标绘制；示意性布局则调整 `MODULE_CLUSTERS` 的椭圆中心、尺度和密度。
- **更新标注**　通过 `LABELS` 和 `LEGENDS` 更换模块名及颜色键；同步修改 `annotations()` 中观察窗口和连接线的端点，使局部图对应正确区域。

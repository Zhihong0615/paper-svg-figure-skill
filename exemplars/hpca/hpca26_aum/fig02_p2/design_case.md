# 共享处理器与 AMX 局部放大图 · Processor block diagram with an AMX detail

*AUM: Unleashing the Efficiency Potential of Shared Processors with Accelerator Units for LLM Serving*, HPCA 2026, Fig. 2.

> Fig. 2: The block diagram of modern CPU with accelerator units and the implementation of typical AMX.

按参考图的 1082 × 425 px 裁切范围复刻。最终 ink IoU 为 **0.9722**，MAE 为 **3.44**（RGB 通道取值 0–255）。标签使用 Lato，字形边缘与原图略有差异。

## 适用原文场景 · When to use

当段落既要说明加速指令如何进入通用处理器流水线，又要解释专用单元的吞吐量和寄存器容量时，可以采用此构图。执行端口交代单元位置，核与缓存框图提供资源共享背景，局部放大图承载计算阵列和存储容量的细节。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文概念 | 视觉编码 | Python 绘制位置 |
|---|---|---|
| 每核 AU 与常规功能单元共享指令流 | 上方展示取指、解码、重命名和调度模块，Port0 一行并列 ALU、Vec.、DIV 与红框 AMX | `pipeline()`、`PIPELINE_LABELS` |
| 核共享数据访问路径，DSA 位于流水线外 | 左下图将物理核、硬件线程和缓存置于处理器框内，DSA 与末级缓存并列，NUMA 内存在框下 | `processor()`、`PROCESSOR_LABELS` |
| AMX 内含 TMUL 和二维寄存器阵列 | 从 AMX 下方引出两条虚线，连接浅蓝详图。TMUL 与 TILECFG 分居两侧，双向箭头表示数据交换 | `accelerator()`、`arrow()` |
| TMUL 每周期执行 1024 次 BF16 运算 | 两排 PE 与省略号表示阵列重复，底部标签给出精度及吞吐量 | `pe_columns`、`pe_tops`、`TMUL_LABELS` |
| 八个二维寄存器各为 1 KB | reg0、reg1 与省略号示意寄存器组，底部标出“8 * 1KB” | `tile-registers` 组、`REGISTER_LABELS` |

## 可迁移改造点 · Adaptation guide

- 更换 ISA 或加速单元时，在 `pipeline()` 中调整端口上的功能框和强调箭头，在 `PIPELINE_LABELS` 中更新名称与位置。
- 更换阵列规模时，联动修改 `LAYOUT` 中的 PE 列位置、`accelerator()` 中的行距及寄存器矩形，以及对应的标签表。吞吐量、精度和容量取自新论文。
- `LAYOUT` 控制画布、裁切线和三块区域的边界。`PALETTE` 控制强调色及填色，`FONTS` 和 `TYPE_METRICS` 控制字形大小与排字。标签表每行依次指定文字、起始横坐标、基线和缩放率。

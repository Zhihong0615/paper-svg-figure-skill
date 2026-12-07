# 编译器与硬件如何共用一个组号 | Compiler–architecture coordination

**图式**　上下双面板。上层沿编译流程追踪 TB Group 的生成，下层沿硬件连接追踪同一组号的使用。两层之间的实线把 Kernel Info 接到 GPU。

**论文**　*Towards Compute-Aware In-Switch Computing for LLMs Tensor-Parallelism on Multi-GPU Systems*，HPCA 2026，Fig. 8，p. 7。

**Caption**　“Compiler and Architecture Support for TB Coordination. The compiler creates TB Groups according to data dependency, and the architecture uses a synchronizer to align request timing across GPUs.”

**复刻指标**　1093 × 655 px，ink IoU **0.9676**，MAE **4.36**。

## 适用原文场景 · When to use

当论文先解释编译器如何从地址表达式识别可合并请求，随后解释多 GPU 如何让这些请求在相近时刻抵达交换机时，可用一个具体组号贯穿两段论证。读者既能检查两个线程块为何属于同组，也能找到记录该组同步进度的硬件表。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | 对应 SVG 分组 |
|---|---|---|
| 地址表达式与 GPU ID 无关，同一块索引可访问相同位置 | CUDA 编译框下方展开地址公式、归约指令和分组依据 | `mergeable-request-analysis` |
| JIT 将归约替换为 CAIS 变体 | 两条指令上下对照，用绿色标出新增的 `cais`，短箭头表示替换方向 | `cais-insertion` |
| 来自不同 GPU 的线程块可同属一个逻辑组 | 两行均取 BlockIdx = (0, 0)，GPU ID 分别为 0 和 1，Group ID 均为 0 | `tb-group-formation` |
| 内核启动元数据引导运行时协调 | JIT 输出 SASS Code 和 Kernel Info，两张折角文档的连接线汇入 GPU | `compiler`、`gpu` |
| GPU 同步器跟踪活动组，与调度器和交换机交换信号 | 从 GPU 的 Sync 引出虚线放大框，列出状态表及 notify、sync、req、resp 接口 | `synchronizer` |
| 交换机按组计数，收齐请求后广播放行 | Switch 内突出 Group Sync Table，右上放大框展开 Group ID 与 Count 两列 | `switch`、`group-sync-table` |

## 可迁移改造点 · Adaptation guide

- 在 `compiler()` 中替换输入、中间表示、输出文件和指令示例。用 `table()` 的列边界、行边界、单元格内容和基线重建分组实例。
- 在 `architecture()` 中更换硬件模块与端口。用 `arrow()` 表示信号方向，`bus()` 表示双向连接，虚线将局部模块连到细节框。
- 用 `LAYOUT` 调整画布、面板分界和主要模块外框，并同步移动关联标签与连线端点。`PALETTE` 控制面板、表格与指令强调色，`FONTS` 控制字体。新标签默认使用标准排版；需要匹配已有图稿时，可在 `TYPE_LAYOUT` 中微调基线和字宽。

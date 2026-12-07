# 请求驱动的 NPU 仿真架构图 · Request-driven NPU simulation

**论文 / Source** — *PyTorchSim: A Comprehensive, Fast, and Accurate NPU Simulation Framework*, MICRO 2025.  
**图注 / Caption** — “Figure 1: Overview of PyTorchSim framework.”  
**复刻验证 / Fidelity** — 2094 × 410 px，ink_iou = 0.9796，MAE = 3.48（RGB 取值 0–255）。

## 适用原文场景 · When to Use

当系统概述需要同时回答“请求从哪里来”“编译器交付什么”和“硬件模型如何执行”时，可使用这种横向架构图。本文第 4 页描述从 PyTorch 中间表示到 NPU 机器码的转换，第 9 页说明批大小会影响张量尺寸和分块方式。两段合读即可解释为何调度器在编译器上游，以及为何运行时还需要一条通向缓存的查询路径。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码及其含义 | Python 实现 |
|---|---|---|
| 请求描述包含模型、输入和到达时间分布。调度器可把同一 DNN 的请求组成批次。 | 顶部输入进入负载生成器，多列队列在同一调度器汇合，再向右启动运行时。 | `request_stage()`、`LAYOUT["queues"]` |
| Inductor 后端接收 Aten IR 和 loop-level IR，经 MLIR、LLVM 生成机器码。 | 两条命名箭头进入编译器框，右侧机器码连线分叉到时序和功能模型。 | `software_stage()`、`compiler_marks()` |
| 功能模型处理张量，时序模型给出计算延迟。 | 输入和输出张量用相反方向的实线表示。独立虚线标出可选的数据相关属性。 | `arrow()` 的折点和 `dash` 参数 |
| 相同 DNN 和批大小的后续请求可复用编译结果和 TOG。 | 底部的 TOG lookup 从运行时直达缓存，与上方写入缓存的路径区分。 | `tog-cache` 分组和 `LAYOUT["cache"]` |
| TOGSim 调度 tile，NPU 可按核心子集分配资源。 | 蓝色区域内，橙色小块从解析器进入调度栈，再送往并列核心。双向箭头连接核心、互连、控制器和 DRAM。 | `hardware_stage()`、`tile_strip()`、`dispatch()` |

## 可迁移改造点 · Adaptation Guide

- **改变工作负载。** 调整 `LAYOUT["queues"]` 中各队列的位置，并在 `request_stage()` 修改批处理入口及标签。
- **替换编译链。** 在 `software_stage()` 更换 IR、编译器和模型名称，再按实际输入输出调整 `arrow()` 的端点与方向。
- **调整硬件规模。** `tile_strip()` 的 `layers` 参数控制可见堆叠深度。`hardware_stage()` 的核心行与 `LAYOUT["memory_rows"]` 分别定义核心和存储通道的位置。省略号表示有更多实例。
- **保持跨图一致性。** `PALETTE` 定义分区与 tile 的颜色，`FONTS` 定义正文和标题字体。改名后用 `label()` 的宽度参数控制文本与边框的间距。

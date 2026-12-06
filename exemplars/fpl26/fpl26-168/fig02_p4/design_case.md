# 同构双面板架构图 · Hardware-to-simulation mapping

**论文来源 / Source**　*Cocotb-PYNQ-PR: From Co-Simulation to Deployment — A Unified DFX Framework for PYNQ*，FPL 2026，图 2，第 4 页。

**原图图注 / Caption**

> Fig. 2. Physical DFX and its simulation mapping, drawn as the same picture. (a) On hardware, the PS runs the Python/PYNQ application while reconfigurable modules eject and insert at fixed partition slots on the decoupled static fabric. (b) In simulation the structure is mirrored: the fabric becomes the single persistent cocotb/static Verilator process (the Python test drives it in-process via VPI), each partition slot becomes a DPI-bridge stub, and each RM becomes an OS process (gaussian3x3.v, sobel_mag.v) that the framework kills and restarts behind the bridge—so an RM swap is a process swap while the static region keeps running (mechanism detailed in Sections IV-D–IV-F).

**复刻结果 / Fidelity**　1087 × 800 px，ink_iou = 0.9823，mae = 2.35（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当段落给出“一个静态进程加上每个分区各一个进程”的 N+1 结构，并解释模块替换时哪些部件继续运行，可用上下两幅相同视角的架构图。读者沿同一分区的位置向下看，即可从硬件插槽找到仿真桥，再找到该分区的共享内存。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | 对应代码 |
|---|---|---|
| PS 上的 Python/PYNQ 应用；仿真中的 Python 测试经 VPI 驱动 cocotb | 两幅图左端均使用蓝色控制块，上下表面分别标出执行环境和接口 | `LAYOUT['host']`、两组面板标签 |
| 静态逻辑在 RM 替换期间持续运行 | 整块绿色基座贯穿两个分区，两幅图右端都标有 static | `chassis()`、`LAYOUT['fabric']` |
| 每个固定硬件分区对应一个 DPI bridge | 深绿色平行四边形和边缘触点重复出现，分区编号上下对应 | `chassis()` 中的 slot 和 contacts 分组 |
| 比特流替换对应 OS 进程退出和启动 | 橙色表示已放置的模块，淡红和淡黄表示移出与移入的模块；文件后缀由 .bit 变为 .v | `LAYOUT['modules']`、`dashed()`、两组面板标签 |
| 每个桥对应自己的内存映射区域 | 紫色下层分成两个具名区域，虚线将其四角与桥的位置对齐 | `memory()`、`partition-{i}-mapping` |

## 可迁移改造点 / Adaptation Guide

- 更换技术栈或模块名称时，编辑 `HARDWARE_LABELS` 和 `SIMULATION_LABELS`。每条记录给出文字基线坐标、内容和字号。
- 增减分区时，同步调整 `chassis()` 中的插槽和触点、`memory()` 中的区域与投影线，以及对应编号标签。保留上下两层相同的排列顺序。
- 修改透视或间距时，从 `LAYOUT` 中的块体尺寸、深度向量和 `simulation_transform` 入手。用 `PALETTE` 与 `FONTS` 统一替换配色和字体。

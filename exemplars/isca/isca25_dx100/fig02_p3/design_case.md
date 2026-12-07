# 系统集成与微架构放大图 · System integration and microarchitecture detail

**论文来源**　*DX100: A Programmable Data Access Accelerator for Indirection*，ISCA 2025，图 2，第 3 页。

**原图图注**　“Figure 2: (a) DX100 is integrated as a shared memory-mapped accelerator to the system. (b) DX100 architecture.”

**复刻指标**　988 × 488 px，ink_iou = 0.9949，mae = 3.45。

## 适用原文场景 · When to use

当架构概述先交代新硬件接入系统的位置，再解释它如何完成工作时，可以用这组双面板。本文先说明多个 CPU 核如何共享内存映射的 DX100，再说明 DX100 如何以 tile 为单位执行批量访存。左图让读者找到加速器，跨面板虚线把视线从该模块引到右图的内部结构。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文中的关系或功能 | 图中的视觉编码 | 对应源码 |
|---|---|---|
| 多核经片上网络共享 DX100，系统还有末级缓存和多个内存控制器 | NOC 云形居中，折线连接 DX100、LLC 和 MC。核心与 MC 两行均以首末实例和省略号表示重复 | `SYSTEM`、`SYSTEM_WIRES`、`CLOUD` |
| 右图展开左图中的同一台加速器 | 从 DX100 框右侧两角引出虚线，落在右面板左侧两角 | `magnification-guides` 组 |
| Scratchpad 保存源与目的 tile，支持顺序访问与间接访问 | 宽 Scratchpad 框跨在两个访问单元上方。Stream Access 对应连续读写，Indirect Access 对应按索引访问 | `UNITS`、`UNIT_WIRES` |
| Register File 保存标量，Range Fuser 合并短循环，ALU 计算条件并变换索引 | 顶排三个并列模块分别标出这些职责 | `UNITS` |
| Controller 管理指令，Coherency Agent 跟踪已缓存的 scratchpad 数据 | 两个独立模块上下排列，通过虚线相连 | `UNITS`、`DASHED_WIRES` |
| DX100 对接核心、缓存和内存 | 底部 Interface 外框嵌套三个有名端口，体现同一接口下的三个通信对象 | `INTERFACE`、`PORTS` |

## 可迁移改造点 · Adaptation guide

1. 在 `SYSTEM` 中替换主机组件与被展开的设备。移动设备时，同步调整 `SYSTEM_WIRES` 和两条放大虚线的端点。
2. 在 `UNITS` 中按新论文的数据共享与控制关系排列单元。每项定义 SVG 组名、矩形边界、填色和文字基线。再用 `UNIT_WIRES`、`DASHED_WIRES` 连接实际通信的模块。
3. 在 `PORTS` 中增删外部接口，并调整 `INTERFACE` 的宽度。`LAYOUT` 控制面板与画布，`PALETTE` 和 `FONTS` 控制样式。新标签默认居中排版，原图标签的字距可在 `TYPESETTING` 中调整。

# 系统总览与计算单元展开图 · Accelerator overview and unit detail

**论文来源**　*FPGA Acceleration of Fully Homomorphic Encryption with Adaptive Key Switching*，FPL 2026，Fig. 3，第 5 页。

**Original caption**

> Fig. 3. (a) Overall architecture of the accelerator; (b) Architecture of the compute array. Each core supports three-operand instructions (add, multiply, or MAC). Only two inputs are shown for simplicity. The third operand is maintained in an additional 64-bit register.

**复刻指标**　1080 × 409 px，ink_iou = 0.9862，mae = 3.10（RGB 通道范围为 0–255）。

## 适用原文场景 · When to use

当原文先解释调度器如何协调计算、置换和存储，再说明并行阵列如何用两种位宽执行不同任务时，可采用此图式。左图交代阵列在整机中的位置，右图展开一个代表性单元，用倍数标记保留阵列规模。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中的视觉编码 | 对应绘图结构 |
|---|---|---|
| 调度器协调计算与置换，并根据密文元数据切换模式 | 左图黄色顶栏横跨两个执行模块，虚线箭头表示调度关系 | `overview()` 中的 `datapath-scheduler` 组 |
| Compute Array 与 Permute Unit 共享多银行暂存器 | 两个灰框并排，各以标注 256 lanes 的双向粗箭头连接同一浅色长条 | `modules`、`lane_bus()`、`LAYOUT["lane_count"]` |
| 加速器通过 HBM 子系统访存 | Gather-Scatter Unit、AXI 接口、HBM Controller、两块 HBM Stack 自上而下分层 | `memory-hierarchy` 组与 `LAYOUT["axi_lanes"]` |
| 阵列含 256 个单元，寄存器文件保存模数链等参数 | 右图将控制与模数寄存器置于虚线框外，框内画一个单元，框下标记 ×256 | `broadcast-inputs`、`compute-unit` 与 `unit_count` |
| 每单元含两个 32-bit Regular Core 和一个 62-bit KLSS Core | 蓝色常规核分列两侧，紫色 KLSS 核居中。红、黄箭线分别标识 32、62 位数据通路 | `LAYOUT["cores"]`、`wire()` 与 `datapath-legend` |
| 三操作数指令在图中简化为两个可见输入 | 两个 64-bit 输入经黑色梯形分配至三个核。图注交代第三操作数保存在额外的 64-bit 寄存器中 | `compute_detail()` 的输入框、梯形和折线 |

## 可迁移改造点 · Adaptation guide

- **改变并行规模**　分别修改 `LAYOUT["lane_count"]` 和 `LAYOUT["unit_count"]`。前者是接口并行度，后者是硬件实例数。
- **改变计算单元**　修改 `LAYOUT["cores"]` 的位置、核名和配色，同时调整 `compute_detail()` 中每条折线的起点、拐点和目标端口。位宽改变时同步修改图例。
- **替换存储层次**　在 `overview()` 中调整模块和存储条带，用 `axi_lanes` 指定接口箭头的位置。新标签可用 `label()` 的宽度和基线参数对齐。
- **调整版式**　在 `LAYOUT` 设置画布及面板边界，并随之移动内部组件。通过 `PALETTE` 和 `FONTS` 统一颜色与字体。

# 从交换机端口放大到请求合并单元 · Port datapath with table detail

**论文来源**　*Towards Compute-Aware In-Switch Computing for LLMs Tensor-Parallelism on Multi-GPU Systems*, HPCA 2026，图 5。原图题注为 “Fig. 5: Switch Micro-architecture for CAIS.”

**复现指标**　1083 × 1229 px，ink_iou = 0.9662，mae = 4.30。

## 适用原文场景 · When to Use

当一段架构描述同时回答“新单元位于哪里”和“它如何处理一次请求”时，可采用这种布局。本文第 5 页先定位 NVSwitch 数据通路的改动，再解释地址与请求类型如何决定会话匹配，以及会话如何保存中间结果。读者可以从 Port 1 沿虚线找到端口详图，再从硬件模块向上查看其表项。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 绘图入口 |
|---|---|---|
| 扩展 NVSwitch 数据通路以支持 CAIS 指令 | 上层保留四个 GPU、四个端口与交换结构，用虚线框选 Port 1；下层展开该端口的收发通路 | `fabric()`、`port_shell()` |
| 在端口内增加专用 Merge Unit | 浅蓝底与蓝色虚线边界圈定新增逻辑，Req、Resp 和 CAIS Flag 位于接口处 | `merge_unit()`、`port_shell()` |
| CAM 按内存地址和请求类型匹配 | Addr 与 Is Load 进入 CAM Lookup Table；上方黄色表项展开 Valid、Addr、Load 三个字段 | `tables()` 中的 `cam-entry`、`merge_unit()` |
| 命中已有会话时合并，未命中时新建条目 | hit、ptr 连向 Merging Table；miss 从控制单元引至下方请求路径 | `merge_unit()` 中的控制单元与连线 |
| 每个会话保留加载数据或归约部分和 | 黄色表格展开 Status、Count、Content Array；Load-Wait 和 Load-Ready 区分加载状态，Reduction 行和 Vec. ALU 对应归约处理 | `tables()` 中的 `merging-entry`、`merge_unit()` |

## 可迁移改造点 · Adaptation Guide

- **替换系统拓扑**时，调整 `GPU_BOXES`、`PORT_BOXES` 及 `fabric()` 中的端口连接和放大引线。`LAYOUT` 控制画布与三层外框，内部坐标以画布像素表示。
- **替换请求协议**时，在 `port_shell()` 中改收发路径、选择器与标志位，在 `merge_unit()` 中同步更新信号端点和编号圆标。
- **替换表项结构**时，在 `tables()` 中同步修改字段名、分隔线、跨列范围和状态行，并将虚线引向对应模块。
- **统一论文样式**时，修改 `PALETTE` 和 `FONTS`。`TEXT_METRICS` 记录原图标签的光学居中与字宽修正，新标签默认采用所选字体的自然宽度。

# 分层任务调度网络 · Hierarchical task-scheduler network

**来源 / Source**　*NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*，FCCM 2026，图 2，第 2 页。

**原图注 / Caption**　“Multi-FPGA support for Cilk-like task parallel accelerators. The core concept is single-chip schedulers are connected via a high-bandwidth network, constructing a multi-FPGA scheduler. A new latency-insensitive region, across FPGAs, exploits bandwidth to hide the higher connection latency.”

**复刻指标 / Fidelity**　969 × 809 px，ink_iou = 0.9823，mae = 2.26（RGB 通道范围 0–255）。

## 适用原文场景 / When to Use

当论文论证“单芯片内的调度结构可以扩展到多芯片”时，可用此图同时交代复用的单元和新增的通信层。NetCilk 的论据是任务彼此独立、耦合较松，因此各 FPGA 可沿用片内任务队列与处理单元，并通过高带宽互联隐藏较高的跨片通信延迟。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 绘图入口 |
|---|---|---|
| 多个单片调度器组成跨片调度器 | 右侧 FPGA 1 与 FPGA n 各有独立边框，中间四个方点表示省略的实例 | `PANELS`、`draw_panel`、`omitted-fpgas` 组 |
| 片内平衡任务负载 | 每片内重复两组 Task Queue 与 Task PE，方向相反的箭头表示双向通信 | `rows`、`arrow` |
| 片内网络延迟较低 | Local Network 框内加粗 Lower Latency，浅绿色底标记片内延迟不敏感区 | `net_top`、`shade`、`PALETTE["local"]` |
| 利用带宽隐藏较高的跨片延迟 | 左栏单列 Inter-FPGA Network，两条粗双向箭头穿过芯片边界，竖排标签标出连接带宽特征 | `draw_fabric`、`inter-fpga-links` 组 |
| 在原有架构上扩展系统 | 左栏斜体 New NetCilk 与各芯片底部 Modified HardCilk 标明组件归属 | `draw_fabric`、`draw_panel` 中的底部标签 |

## 可迁移改造点 / Adaptation Guide

- **系统规模**　用 `PANELS` 配置代表实例的名称、边框和行位置。芯片较多时保留首末实例，调整省略点与跨片箭头的位置。
- **片内拓扑**　修改 `rows` 的队列与 PE 坐标来增减执行通道，同时扩展芯片边框和着色区域。`arrow` 的 `both`、`width`、`head` 控制方向、线宽和箭头大小。
- **术语与样式**　在两个绘图函数中替换组件名与延迟标签，用 `FONTS` 调整字号，按最长标签校核 `LAYOUT` 的框宽。用 `PALETTE` 统一设置片内与跨片区域颜色。

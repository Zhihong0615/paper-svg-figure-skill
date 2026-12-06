# 双 FPGA 经中心交换机互连 / Two-FPGA switched interconnect

**来源 / Source**　*NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*，FCCM 2026，图 7。

**原图注 / Caption**

> Fig. 7: HiveNet IP. AMD provides HiveNet as part of AlveoLink IP as an example of inter-FPGA communication. HiveNet provides lossless connections, through AXI4-stream ports, between FPGAs with a round-trip latency of 1 µs.

**复刻指标 / Fidelity**　1930 × 297 px，ink_iou = 0.9192，mae = 2.13（灰度范围 0–255）。

## 适用原文场景 / When to Use

当段落解释内核如何通过板内流接口接入跨 FPGA 网络时，可用此图让读者从一端的 Master 端口沿箭头追踪到另一端的 Slave 端口。两侧重复板内结构，中间共用交换机，适合同时交代模块归属、收发方向和星形网络的连接方式。图注中的 1 µs 指 AlveoLink 往返时延；论文仿真另取 2 µs。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 实现 |
|---|---|---|
| 两个 FPGA 上的内核经网络通信 | 两个带编号的外框界定板内模块，共享交换机位于框外 | `NODES` 的 `frame`、`title` 与 `LAYOUT["switch"]` |
| HiveNet 对内核暴露 AXI4-Stream | 双行端口框按 Master、Slave 分流；Master 箭头指向 HiveNet，Slave 箭头指向端口 | `streams`、`roles` 与 `fpga()` 中的端口连线 |
| HiveNet 的本地存储器接口 | Memory 位于 HiveNet 上方，带 AXI4 标签的双向箭头连接二者 | `memory`、`hive` 与 `link(..., both=True)` |
| CMAC over QSFP | GT 嵌入 CMAC 边角，折线从 GT 跨越 FPGA 边界接到 QSFP | `cmac`、`gt`、`port` 与 `network-link` 分组 |
| 星形网络中的节点各自接入中心交换机 | 每个 QSFP 以独立的双向垂线接到同一 Network Switch | `link()` 与 `network-switch` 分组 |

## 可迁移改造点 / Adaptation Guide

- 更换板内模块时，编辑 `NODES` 中各矩形的左、上、右、下边界及 `roles`。协议和模块名称在 `fpga()` 中修改。
- 改变拓扑时，在 `LAYOUT` 中调整画布和交换机边界，并在 `fpga()` 中相应调整节点朝向和连线端点。折线路径由 `link()` 的点序列控制。
- 调整出版样式时，使用 `FONTS` 设置字体与字号，使用 `PALETTE` 设置墨色与底色，使用 `LAYOUT` 设置线宽与箭头尺寸。

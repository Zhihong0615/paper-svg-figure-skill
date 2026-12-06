# 地址分流与仲裁汇合 · Address-based routing and arbitration

**论文来源 / Source**　*NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*，FCCM 2026，第 5 页，图 11。

**原图注 / Caption**

> Fig. 11: Remote notifier server architecture. It filters addresses sent to the argument notifier and checks whether the address of the counter targets the current or a remote FPGA. It forwards the addresses to the correct FPGA and listens for incoming addresses to forward to the local argument notifier server.

**复刻指标 / Fidelity**　864 × 378 px，ink_iou = 0.9276，mae = 1.58。

## 适用原文场景 / When to Use

当论文需要解释“从哪个字段判定请求归属、请求随后送到哪里”时，可用这种图。NetCilk 以计数器地址的高位标记所属 FPGA。沿上方路径可以追踪发往远端的地址，沿下方路径可以看到远端来件如何与本地来件共用同一个服务端口。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中的编码 | draw.py 中的位置 |
|---|---|---|
| 本地通知网络提供计数器地址，高位标记所属 FPGA | 红色地址线进入 Demux，分支从下方送入选择信号；加粗 Upper Bits | ROUTES 中的 counter-address、address-upper-bits |
| 弹性解复用器按归属选择目的地 | 左窄右宽的 Demux 有两个输出，黑色直连线把本地地址送到 Arbiter | BLOCKS 中的 demux、ROUTES 中的 local-address |
| 将非本地地址转发至目标 FPGA | 紫色折线越过仲裁器，向下指向 Inter-FPGA Master，to Remote 加粗 | remote-send、LABELS 中的 outbound |
| 接收其他 FPGA 发来的地址 | 绿色折线从 Inter-FPGA Slave 进入 Arbiter 的下方输入，from Remote 加粗 | remote-receive、LABELS 中的 inbound |
| 两路来件共用本地参数通知服务 | Arbiter 汇合两路输入，金色箭头指向本地服务 | BLOCKS 中的 arbiter、ROUTES 中的 local-delivery |

## 可迁移改造点 / Adaptation Guide

- **改变判定字段**时，在 LABELS 的 selector 中替换字段名，并将控制线的箭头尖端对齐到相应模块。
- **改变拓扑**时，在 BLOCKS 中设置模块顶点，在 ROUTES 中指定每条线的拐点与终点。arrow() 根据末段方向计算箭头。
- **调整版面与样式**时，用 LAYOUT 设置画布与轮廓宽度，用 PALETTE 调整通路颜色，用 FONTS 和 LABELS 调整字号、文字中心、基线及字重。运行 `python3 draw.py` 即可重新生成 SVG。

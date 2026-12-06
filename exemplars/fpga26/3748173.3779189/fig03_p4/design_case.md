# 三级硬件架构放大图 · Top-down hardware architecture

**论文来源 / Source**　Jindong Li et al., *Hummingbird+: Advancing FPGA-based LLM Deployment from Research Prototype to Edge Product*, FPGA 2026, Figure 3（3748173.3779189）。

**原图图注 / Caption**　“Figure 3: Top-Down overview from platform level, SoC level, downto accelerator level.”

**复现指标 / Fidelity**　2125 × 459 px，ink_iou = 0.9698，mae = 3.98。右侧面板沿用原图的 “(B)” 编号。

## 适用原文场景 · When to use

适用于系统设计章节首次介绍硬件全貌的段落。本文第 3 页按定制 PCB、片上系统、加速器架构的顺序展开。读者需要在每次切换尺度时认出被展开的部件，也需要看清该层内部的连接关系。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | draw.py 中的实现 |
|---|---|---|
| “customized PCB platform” | 左图按板上位置排布电源、GPIO、存储器和芯片。浅蓝色芯片框是第一次放大的起点。 | `platform()`、`LAYOUT["ram_rows"]` |
| “system-on-chip (SoC) organization” | 中图将加速器置于 Zynq IP 与存储接口之间。端口名和位宽紧邻对应箭头，时钟连接另置于下方。 | `soc()`、`bus()`、`pointer()` |
| “top-down overview” | 两组虚线分别从芯片框和加速器框延伸到下一面板的上下边缘，保留每次放大的来源。 | `zoom()` |
| “accelerator architecture” | 右图展开控制器和处理器阵列。处理器 0、1、N−1 共享同一内部结构，省略点表示中间实例。底部有向连线和右侧图例解释指令与数据的流向。 | `architecture()`、`processor()`、`PALETTE` |

## 可迁移改造点 · Adaptation guide

- **改层级与版面**　用 `LAYOUT["canvas"]` 和 `LAYOUT["panels"]` 分配画布与面板宽度，再把两次 `zoom()` 的起点对准新图中要展开的部件。
- **换板卡或 SoC**　在 `platform()`、`soc()` 中替换部件框、端口行及相应标签。标签行给出文字、基线起点、字号和末字起点距离，便于同时调整字距。
- **换计算阵列**　在 `processor()` 中修改单个处理器的级数和反馈线，再同步调整 `processor_x`、处理器标题、跨实例总线端点及图例。

# 单设备架构与多通道分发 · Device architecture with channel fan-out

**论文**　*PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference*，ASPLOS 2025。  
**原图注**　Figure 5. CXL Device Architecture.  
**复刻验证**　1040 × 548 px，ink_iou = 0.9670，mae = 2.81。

## 适用原文场景 · When to use

当一段架构描述同时回答“数据从哪里来”和“由谁决定下一步操作”时，可在同一设备边界内叠加数据流与控制流。本文第 5 页说明 CXL 端口、通信控制器和共享缓冲区如何配合，第 6 页说明主机指令如何进入设备、被译码并分发到 PNM 单元和 PIM 通道。两条叙述共享硬件模块，读者可以沿各自的箭头阅读。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中编码 | Python / SVG 定位 |
|---|---|---|
| 设备间通信由控制器协调，涉及端口与共享缓冲区 | 顶部横排三模块，黑色双向箭头表示跨设备数据流，蓝色双向箭头表示设备内数据流 | `BLOCKS`，`device-data-paths` |
| 主机向每台设备的 2 MB 指令缓冲区发送 CENT 指令 | 端口右侧的浅蓝色容量框，通过蓝色箭头连到 Decoder | `instruction-buffer`，`decoder` |
| 算术指令译成微操作，分派给 PNM 和 PIM 控制器 | 从 Decoder 向右、向下分支的橙色虚线，箭头指示控制方向 | `decoder-control-paths`，`flow()` |
| 读写事务交由 PIM 控制器处理，多个通道具有相同结构 | 黑色总线接入 PIM Ctrl，下方连接 GDDR6-PIM。两个代表通道之间用 x16 和省略号表示重复 | `CHANNELS`，`channel-multiplicity` |

## 可迁移改造点 · Adaptation guide

- 在 `BLOCKS` 中更新模块名称、容量、矩形范围和文字基线。移动模块后，同步调整 `draw()` 中接入该模块的箭头端点。
- 在 `CHANNELS` 中设置代表通道的横向范围与总线接点，用 `LAYOUT["count"]` 设置实际通道总数。
- 用 `PALETTE` 调整缓冲区、计算模块及三类流的颜色。`flow()` 同时绘制正文连线和图例箭头。`FONTS` 和 `LAYOUT` 分别控制文字、画布与线宽。

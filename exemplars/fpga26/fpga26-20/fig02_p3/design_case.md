# 异构 FPGA 加速器系统架构图 · FPGA accelerator system architecture

**论文来源**　FPGA ’26，*TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs*  
**原图图注**　“Figure 2: System Architecture of TeLLMe”  
**复现指标**　1058 × 758 px，ink_iou = 0.9956，mae = 3.44。

## 适用原文场景 · When to use

当论文从算法转入硬件实现，需要说明哪个单元执行 prefill 与 decode、权重和 KV 缓存存在哪里，以及计算单元如何访问 DDR 时，可采用此图式。读者可沿纵向追踪一条计算或访存路径，再横向比较多个引擎共享的控制逻辑。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中的编码 | 对应源码 |
| --- | --- | --- |
| 处理系统与可编程逻辑分工 | 左侧淡紫色 Zynq PS 容器列出前后处理，右侧淡黄色 PL 容器包围计算引擎 | `LAYOUT["ps"]`、`LAYOUT["pl"]` |
| Prefill 存入 KV，decode 读取缓存 | RPA 与 DA 各自成列，下方缓冲区显式标出 K cache；橙色横条连接控制路径 | `ENGINES`、`BANKS`、`top-level-control` |
| TLMM 与量化、反量化和逐元素运算融合 | 将各操作叠放在 TLMM-FUSE 的同一紫色列内，侧边箭头接入通道最大值缓冲区 | `draw_engines()`、`signal-routes` |
| WBMU 调度 DDR 权重传输与 URAM 访问 | 分层画出 Load、Acess（沿用原图拼写）和黄色 Weight URAM Buf，以双向箭头表示片上访问 | `weight-management` |
| HP0、HP1、HP3 并行传权重 | 底部绘出四个 HP 口与三个 QoS 通道。HP1 与 HP2 共用中间的 QoS，三个权重端口分别接入不同通道 | `draw_interfaces()`、`signal-routes` |

## 可迁移改造点 · Adaptation guide

- 替换计算模块时，编辑 `ENGINES` 中的列标题、左右边界、分层高度及标签基线。若数据依赖变化，同步调整 `signal-routes` 中的折线端点与箭头方向。
- 替换存储组织时，编辑 `BANKS` 的权重、临时变量和缓存分区，并协调 `LAYOUT["hp_x"]`、QoS 位置和连线，使每条路径落在对应接口上。
- 复用版式时，用 `PALETTE` 和 `FONTS` 统一外观，调整 `LAYOUT` 中的画布与容器尺寸。独立插图可省略用于复现论文裁切边缘的 `page-header` 组。

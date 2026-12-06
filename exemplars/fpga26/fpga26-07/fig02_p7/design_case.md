# 双后端 FPGA 编译流程 · Dual-backend FPGA compilation workflow

**论文**　*HGQ: High Granularity Quantization for Real-time Neural Networks on FPGAs*，FPGA 2026，图 2。

**原图注**　“Figure 2: Overall workflow of the HGQ framework. The dark blue flow uses the da4ml backend, and the brown flow uses the hls4ml backend with optional DA optimizations.”

**复刻结果**　1710 × 405 px，ink_iou = 0.9016，mae = 3.00。

## 适用原文场景 · When to use

当方法段落说明同一个训练好的模型如何通过两种后端部署到同一器件，而读者需要判断各自生成什么代码、接下来调用哪些工具时，可用这种分叉后汇合的流程图。HGQ 的两条路径在 RTL 处汇合。下支路多出一个 HLS 工具框，说明生成 HLS 代码后还要经历哪一步。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文中的概念 | 图中的编码 | Python 绘图入口 |
|---|---|---|
| 用 HGQ 量化层构建并训练模型 | 左侧神经网络与 HGQ 标识，两条箭头共用此起点 | `network()` |
| da4ml 针对 II = 1 的设计，可直接输出 Verilog/VHDL | 上方深蓝支路绕过 HLS 工具框，抵达 RTL 接口 | `da_logo()`、`draw()` 中的 RTL 折线 |
| hls4ml 输出 HLS 代码，支持多种后端 | 下方深红箭头串起 hls4ml、HLS Backends 与综合工具框 | `hls_logo()`、`backend_panel()` |
| hls4ml 可选用分布式算法优化 | 两支路之间的常数矩阵向量乘法示意、加法器图和一对弯箭头 | `optimizations()`、`draw()` |
| RTL 进入共同的硬件实现流程 | 共用的综合与布局布线工具框，经黑色箭头通向 FPGA 芯片 | `implementation()`、`fpga()` |

## 可迁移改造点 · Adaptation guide

- **换模型**　在 `network()` 中修改 `layers` 和 `edges`，用 `LAYOUT['layer_x']` 调整层间距。
- **换编译路径**　在 `draw()` 中修改各条 `arrow()` 的端点和 RTL 折线，使两路在论文实际共享的中间表示处汇合。用 `PALETTE['rtl']` 和 `PALETTE['hls']` 统一分支颜色。
- **换工具或器件**　在对应组件函数中替换标识和标题。工具框边界由 `LAYOUT['backend']` 与 `LAYOUT['implementation']` 控制。整体移动工具及其外框时，可平移相应的 SVG 组。新标题可直接调用 `text()`，原图标字的逐字位置保存在 `LABELS` 中。

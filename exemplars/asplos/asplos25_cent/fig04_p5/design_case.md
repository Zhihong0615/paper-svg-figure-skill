# 系统拓扑与单设备展开图 · System topology with device detail

**论文**　*PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference*，ASPLOS 2025，第 5 页。  
**原图题**　“Figure 4. CENT Architecture.”  
**复刻指标**　905 × 393 px，ink_iou = 0.9276，mae = 2.17。

## 适用原文场景 · When to Use

当段落先说明主机如何连接一组同构设备，再说明每台设备集成哪些模块时，可用这种双面板图。读者沿左侧箭头从 CPU 经交换机读到设备，再沿最右设备旁的虚线转到单设备内部。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文语义 | 图中编码 | draw.py 中的实现 |
|---|---|---|
| Host CPU 驱动系统，CXL switch 负责互连 | CPU 居上，交换机居中。交叉折线标识交换机，双向箭头表示连接 | `host-cpu`、`cxl-switch` 分组，`bidirectional()` |
| 交换机连接 32 台 CXL 设备 | 三个代表性设备框共享同一交换机。“32x”和省略号给出总规模 | `LAYOUT["devices"]`、`LAYOUT["count"]`、`device-count` 分组 |
| 每台设备都包含相同的内部结构 | 两条虚线把一个代表性设备与右侧展开框关联 | `LAYOUT["guides"]`、`device-detail` 分组 |
| 控制器、PNM 单元与 GDDR6-PIM 存储器集成在设备内 | 右框纵向排列三个模块。底部一个框概括原文中的 16 颗存储芯片及每颗的两个通道 | `LAYOUT["modules"]` |

## 可迁移改造点 · Adaptation Guide

- **改变规模**　更新 `LAYOUT["count"]`。若改变示例设备个数，同步修改 `devices`、`device_baselines` 和 `links`，并在 `device-count` 分组中调整省略号位置。
- **替换设备内部结构**　在 `modules` 中逐项指定模块 ID、矩形边界、文字及基线。调整 `detail` 和 `guides` 可把展开框对齐到新的代表性设备。
- **调整版式**　`canvas` 控制画布，`stroke` 控制框线宽度，`PALETTE` 与 `FONTS` 提供配色及默认字体。移动 CPU 或交换机时，在 `build()` 中同步平移对应文字、交换机图标，并更新 `links` 端点。

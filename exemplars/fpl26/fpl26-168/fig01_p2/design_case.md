# DFX 分区连接拓扑对照图 · DFX partition topology comparison

**论文来源**　*Cocotb-PYNQ-PR: From Co-Simulation to Deployment — A Unified DFX Framework for PYNQ*，FPL 2026，Fig. 1。

**原图图注**　“Fig. 1. Configuration options: (1) a single reconfigurable partition, (2) independent partitions with no inter-partition communication, (3) partitions chained through an AXI4-Stream switch.”

**复现指标**　在原图尺寸 2179 × 533 px 下，ink IoU 为 **0.9906**，RGB MAE 为 **3.46**（0–255）。

## 适用原文场景 · When to use

当论文需要说明同一套主机接口如何支持多种硬件连接配置时，可用并排面板展开。本例先交代单分区的数据收发与寄存器访问，再复制接口行展示两个分区独立运行，最后在静态区加入交换结构，说明运行时如何把一个分区的输出送入另一个分区。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文语义 | 视觉编码 | 绘图入口 |
|---|---|---|
| Overlay 在 CPU 侧控制硬件 | 红色宿主框内放置 MMIO、send、recv，接口与 FPGA 侧端口逐行对齐 | `host()` |
| 每个分区具有专用 DMA 数据路径，可独立运行 | 中图有两套收发接口，紫色箭头分别送入和送出对应分区 | `dual_partition()`、`wire()` |
| 寄存器控制与流传输承担不同职责 | 蓝色双向连接通往 AXI Lite；淡紫色圆柱与单向箭头连接 AXI Stream | `cylinder()`、`wire()` |
| 同一分区可在运行时加载不同应用 | 绿色分区卡片前后叠放，露出 App 标签；粉紫色弧形箭头标注 Reconfig | `single_partition()`、`module()`、`annotations()` |
| YAML 的 axis_switch 启用交换结构，ol.chain() 选择分区间路径 | 右图将淡蓝色 Network-on-Chip 框放入黄色静态区，用交叉线表示两行流接口之间的路由 | `dual_partition()` 的 `switched` 参数 |

## 可迁移改造点 · Adaptation guide

- **面板与分区数**　调整 `LAYOUT` 中的 `canvas`、`frames`、`host_x` 和 `partition_rows`。新增一行分区时，同步增加主机接口组、静态区通道和交换端口，并延伸外框。
- **接口与方向**　在 `host()`、`module()` 中更换端口名，在 `dual_partition()` 中修改对应的 `wire()` 起终点。保持同一接口跨面板的纵向对齐，读者即可沿线比较数据路径。
- **应用与样式**　在 `single_partition()` 和 `dual_partition()` 中修改应用名与叠层偏移，在 `annotations()` 中移动重配置弧线。`PALETTE` 与 `FONTS` 统一控制颜色和字体。

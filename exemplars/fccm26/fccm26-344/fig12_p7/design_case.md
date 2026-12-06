# 策略扫描下的效率曲线矩阵 · Faceted efficiency curves

**论文与图号**　*NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs*，FCCM 2026，Fig. 12。

**原图图注**　“Effect of changing the stealing policy (number of tasks stolen across FPGAs per request) on the efficiency of the multi-FPGA scheduler. Increasing the number of tasks stolen per request, within reasonable boundaries, reduces the effect of network latency and bandwidth when crossing the borders of FPGAs.”

**复刻验证**　2030 × 1074 px，ink_iou = 0.9330，mae = 1.67。曲线数据由论文中的矢量折线坐标换算，精度受出版图限制。

## 适用原文场景 · When to use

当实验固定计算资源总量，比较多种硬件配置，并且策略效果可能随工作负载和任务粒度变化时，可采用这种矩阵。本文固定 128 个处理单元。横向阅读 Benchmark 1 和 2，短任务处的多 FPGA 曲线随窃取批量增大而接近单 FPGA 基线，部分超过基线。Benchmark 3 的四幅图差别较小，与作者对其可用并行度较低的解释一致。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文中的量或比较 | 视觉编码 | draw.py 中的对应项 |
|---|---|---|
| 三种不同并行特征的 benchmark | 每个 benchmark 占一行 | draw_panel 中的 row |
| 每次跨 FPGA 窃取 16、32、64、128 个任务 | 批量从左到右递增，标题标出策略 | POLICIES |
| 同样的 128 个 PE 分布在 1、2、4、8 个 FPGA 上 | 蓝圆为单 FPGA HardCilk 基线，橙方、绿三角、红叉为多 FPGA 配置 | SERIES、PALETTE、marker |
| 每个任务耗时 16 至 512 个周期 | 六个离散测量点按实际周期落在线性横轴上 | DELAYS、delay_x |
| 理想耗时（单 PE 耗时除以 128）与实际耗时之比 | 纵轴用百分比表示，折线连接同一配置的测量点 | EFFICIENCIES、efficiency_y |

## 可迁移改造点 · Adaptation guide

- 先确定横向比较的策略和曲线所代表的配置，再修改 POLICIES、SERIES 与 DELAYS。按“benchmark 行 → 策略列 → 硬件配置 → 任务延迟”的次序填入 EFFICIENCIES。
- ROW_MINIMA 控制各行的纵轴下限。原图前两行为 20%，第三行为 15%。跨行比较绝对高度时，可改为一致的下限。
- 更换指标时，在 draw_panel 中同步修改轴标题、范围与刻度。改变面板数量时，用 LAYOUT 调整画布、面板尺寸和间距，用 FONTS 调整字号。每个 SVG 面板的坐标轴、网格、曲线和图例都可单独编辑。

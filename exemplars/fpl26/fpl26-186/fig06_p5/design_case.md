# 算子映射与仿真评估 / Operator mapping and simulator evaluation

**来源**　*NIFA: Nonlinear IMC enhanced FPGA for efficient DNN inference*，FPL 2026，图 6，第 5 页。

**原图图注**　“Fig. 6: Overview of our analytical simulator. VTR-reported Fmax and resource counts are combined with the energy model to produce per-layer latency and energy estimates.”

**复现指标**　1083 × 394 px，ink_iou = 0.9755，mae = 2.41。

## 适用原文场景 / When to Use

适合解释异构加速器评估方法中两条汇合的数据路径。本例中，调度器根据映射策略分派各层算子，VTR 则从 Verilog 实现中取得最高时钟频率和资源计数。读者可以沿两条路径追踪性能分析与指标汇总所需的信息。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python / SVG 定位 |
|---|---|---|
| RTL 实现、映射策略和 IMC 规格共同描述待测系统 | 左侧堆叠三项输入，两支粗箭头分别指向调度器和 VTR | `INPUTS`、`input-specifications` |
| 调度器按算子类型选择计算资源 | 连线标明 Layernorm、Residual 等通往 CLB，VMM 通往 IMC；DIMM 分支连接两类资源 | `system-scheduler`、`compute-routes` |
| FPGA 计算单元与片上存储协同工作 | 浅绿虚线框归组 CLBs/DSPs、BRAM 和 IMC Core，BRAM 的上下箭头连接两端 | `PRIMITIVES`、`hardware-primitives` |
| VTR 提供资源计数和 Fmax | 底部折线从 Verilog-to-Routing 连至输出分析区，终点旁标注测量量 | `verilog-to-routing` |
| 分析层内与层间重叠，再汇总逐层能耗和延迟 | 右侧浅蓝虚线框中的两个方框分别表示 Performance Profiler 和 Metrics Tracker | `ANALYTICS`、`output-analytics` |

## 可迁移改造点 / Adaptation Guide

- 用 `INPUTS`、`PRIMITIVES` 和 `ANALYTICS` 替换规格、资源及分析模块。每行保存名称、方框两角坐标和文字基线。
- 若调度策略改变算子归属，同步修改 `build()` 中 `compute-routes` 的折点及 `notes` 标签，使箭头落到对应资源。
- 用 `LAYOUT` 调整外框与画布尺寸，用 `PALETTE` 和 `FONTS` 调整配色与字体。更换综合工具时，在 `verilog-to-routing` 组更新名称、测量量和连线终点。

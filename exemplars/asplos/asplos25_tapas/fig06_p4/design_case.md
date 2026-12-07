# 双纵轴功耗与温度时序图 · Power and thermal telemetry

**论文来源**　*TAPAS: Thermal- and Power-Aware Scheduling for LLM Inference in Cloud Platforms*，ASPLOS 2025，Figure 6。

**原图图注**　“Figure 6. GPU and memory temperature over time alongside inlet temperature.”

**复刻结果**　1041 × 401 px，ink_iou = 0.9085，像素 RGB MAE = 7.07。五条曲线依据图中可见的负载时段、尖峰和日周期建模生成。局部采样波动为近似重建，误差最大处位于右下象限。

## 适用原文场景 · When to Use

当段落讨论负载升高时哪些部件变热，以及进风温度变化时部件温度是否也随之变化，共享时间轴可以让读者追踪同一时刻的功耗和温度。文中案例来自一台运行非生产负载的测试服务器，观测历时 45 天。负载相对平稳的时段尤其适合观察温度基线和温差。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 论文中的观察 | 图中编码 | 对应代码 |
|---|---|---|
| 工作负载间歇性升高 | 蓝色虚线读左轴瓦数，尖峰的横坐标可与温度峰值对齐 | `power`、`WINDOWS` |
| GPU 显存比 GPU 核心更热 | 红色显存曲线与紫色核心曲线共用右轴，垂直距离可直接读作温差 | `memory`、`gpu`、`temperature_y()` |
| 空气经过服务器后升温 | 橙色出风曲线位于绿色进风曲线上方，同一时刻两线的间距表示空气温升 | `outlet`、`inlet`、`SERIES` |
| GPU 温度对进风温度和负载都敏感 | 绿色曲线给出缓慢变化的环境基线，蓝色功耗突发标出另一种变化时间尺度 | `DAILY`、`QUIET`、`signal_points()` |
| 多周测试中，短峰与持续高负载交替 | 共享日期刻度保留事件的顺序、持续时间和间隔 | `DATE_TICKS`、`axes()` |

## 可迁移改造点 · Adaptation Guide

- **接入实测数据**　在 `signal_points()` 中按时间对齐传感器记录。功耗使用 `LAYOUT` 中的瓦数比例，四路温度统一经过 `temperature_y()`，再将各组点交给 `draw_series()`。
- **复用合成示例**　编辑 `DAILY` 和 `QUIET` 的日均值与谐波系数，调整温度周期。用 `WINDOWS` 设置负载时段，用 `MEMORY_PEAKS` 和 `LATE_RUNS` 设置短峰及后段平台。
- **换版式或测量通道**　修改 `LAYOUT`、`DATE_TICKS` 和 `axes()` 中的刻度范围。同步调整 `SERIES`、`PALETTE` 和 `FONTS`，保持图例名称、线型、单位和曲线一致。

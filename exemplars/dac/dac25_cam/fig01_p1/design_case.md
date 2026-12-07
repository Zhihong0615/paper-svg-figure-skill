# 五轴架构权衡雷达图 · Five-axis architecture comparison

**Paper**　*Configurable DSP-Based CAM Architecture for Data-Intensive Applications on FPGAs*, DAC 2025, Fig. 1.

**Original caption**

> Fig. 1: The Characteristics of current FPGA-based CAM designs. Scalability denotes the achieved CAM size. Performance represents the normalized search and update latency. Frequency is the maximum achievable clock frequency. Integration demonstrates the level of easy integration to an application. Multiple queries stand for the concurrent support to multiple input queries.

**Replica verification**　1046 × 416 px · ink_iou = 0.9368 · mae = 1.15

## 适用原文场景 · When to use

适用于引言中需要同时比较多个架构取舍的段落。本文指出，LUT 方案要兼顾搜索性能与资源效率，部分 LUTRAM 方案还增加了更新前的预处理开销。读者可以沿同一根轴比较各方案，也可以沿同一条线查看单个架构的能力分布。原图没有数值刻度，适合表达相对位置；具体延迟和频率仍需查阅实验数据。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 图中编码 | Python 定义 |
|---|---|---|
| Scalability，已实现的 CAM 容量 | 顶轴，LUT 和 BRAM 在此接近重合 | `AXES`、`PROFILES` |
| Performance，归一化的搜索和更新延迟 | 右轴，本文方案的交点最靠外 | `AXES`、`PROFILES["ours"]` |
| Frequency，最高可达时钟频率 | 右下轴，DSP 基线的紫色交点略超出本文方案 | `PROFILES["dsp"]` |
| Multiple queries，并发输入查询支持 | 左下轴，黑色虚线与聚集在内侧的四条基线分开 | `AXES`、`PROFILES` |
| Integration，集成到应用的难易程度 | 左轴，各条线在同一辐条上的位置可直接比较 | `LAYOUT["hub"]`、`LAYOUT["frame"]` |
| LUT、BRAM、混合资源、DSP 及本文方案 | 橙、蓝、绿、紫实线分别对应四个基线，黑色虚线标出 Ours。右侧图例重复相同线型 | `PALETTE`、`LEGEND`、`stroke_style()` |

## 可迁移改造点 · Adaptation guide

- **替换指标。** 在 `AXES` 中按顺时针顺序修改名称与文字基线坐标，在 `LAYOUT` 中调整画布、中心和外框，并同步更新 `draw()` 中顶部辐条的端点。
- **替换数据。** `PROFILES` 保存原图各边的像素端点。若新论文提供定量数据，先统一各指标的优劣方向，再将每个归一化得分映射到从中心到外框顶点的距离，依次连接相邻交点。
- **替换方案。** 在 `PROFILES`、`PALETTE` 和 `LEGEND` 中使用相同的方案键。右侧图例的样线端点与标签位置可逐行调整。`FONTS` 控制全图字号与字重，`TEXT_SCALE` 可微调特定标签的宽度。

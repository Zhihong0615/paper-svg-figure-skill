# 吞吐停顿总览与单次事件放大 · Throughput stall and event detail

**论文来源**　*NELSSA: A GPU-PNM Heterogeneous System for Mixed-Length LLM Serving via Length-based Request Placement*，MICRO 2026，Fig. 2，p. 3。

**原图注**　“Fig. 2. GPU memory saturation, batch size collapse, and throughput stalls under mixed-length workload on a single H100 GPU (94 GB).”

**复刻验证**　994 × 785 px，ink_iou = 0.9454，mae = 2.59。序列坐标根据论文矢量图及其刻度还原，保留了可见的波动和平台。字体边缘与细线的栅格化仍有轻微差异。

## 适用原文场景 · When to Use

当论文既要说明性能停顿反复出现，又要解释一次停顿中发生了什么，可以采用这种布局。上图定位整次运行中的异常时刻，下方两图共用相对时间轴，使读者能沿同一秒对照资源占用、调度状态和用户可感知的等待。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中如何阅读 | draw.py 编码 |
|---|---|---|
| 混合长度负载下反复出现吞吐停顿 | 从黑色累计请求曲线的局部斜率读取处理进度，暗红圆点标出停顿 | `REQUESTS` 折线、`STALLS` 圆点 |
| 放大一次长请求的影响 | 一对暗红虚线从选中事件连到细节图两端，横轴转为从 +0 起算的秒数 | `stall-detail-connectors` 组、`detail_time` 比例尺 |
| 长上下文的 KV 缓存占用大量 HBM | 中图灰线陡升后形成高位平台，浅灰填充标出已用块数，读左轴 | `KV_BLOCKS`、`kv-block-area` |
| 容量压力使运行批量降至 1 | 同一时段暗红线降至 1 并保持水平，读右轴 | `BATCH` 折线、`batch` 比例尺 |
| 队头阻塞使后续请求积压 | 下图黑线在批量为 1 期间持续上升，读左轴 | `PENDING` 折线 |
| 等待体现在首个 token 的响应时间上 | 下图灰柱按秒显示平均首 token 延迟，读右轴。正文还讨论尾延迟，此处柱高表示均值 | `TTFT`、`average-ttft` 柱组 |

## 可迁移改造点 · Adaptation Guide

- 替换 `REQUESTS` 和 `STALLS` 中的绝对时间与累计值，在 `build()` 中把放大连线的起点移到选中的事件。
- 将 `KV_BLOCKS`、`BATCH`、`PENDING` 对齐到同一事件时间原点。用相同窗口汇总 `TTFT`，并按新实验的采样周期调整柱间距和柱宽。
- 在 `LAYOUT` 中更新各面板、时间轴与纵轴比例，再同步调整 `build()` 里的刻度、事件分界线、单位和图例。用 `PALETTE` 与 `FONTS` 统一跨面板的颜色语义和排版。

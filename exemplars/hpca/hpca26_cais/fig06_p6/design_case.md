# 按请求类型分流的双路径工作流 · Two-branch request workflow

**论文来源 / Source**　*Towards Compute-Aware In-Switch Computing for LLMs Tensor-Parallelism on Multi-GPU Systems*，HPCA 2026，第 6 页。

**原图题注 / Caption**　“Fig. 6: In-switch Micro-Functions Workflow.”

**复刻指标 / Fidelity**　1067 × 637 px，ink_iou = 0.9515，mae = 4.21（RGB 通道范围 0–255）。

## 适用原文场景 / When to Use

当段落描述同一类输入如何触发两种处理流程，并且每条流程都依赖查表结果或累积状态时，可采用此图式。CAIS 的两条路径共用包到达和访问分类入口。左侧说明数据尚未返回时如何暂存加载请求、数据就绪后如何响应；右侧说明同址归约贡献如何在交换机内累加，以及何时发出结果。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应绘图组件 |
|---|---|---|
| NVSwitch 按访问类型选择微功能 | 顶部从 Packet Arrive 指向 Access Type?，两支箭头分别进入蓝色虚线框 | `dispatch` 组、`panel()` |
| 在途请求检测 | 两个面板都沿 Packet Type? → Check CAM Lookup Table → Result? 展开，便于对齐阅读 | `decision()`、两个 lookup 节点 |
| 加载请求合并与缓存响应 | Hit 回到 Status?；Load-Wait 通往暂存请求，Load-Ready 通往发送响应。蓝色编号对应原文步骤 | `load_module()`、`load-step-numbers` 组 |
| 多个贡献在交换机内累加 | Compute Sum 与 Increment Count 同框；Count? 下方标出 nGPU-1，随后释放表项并发出结果 | `reduction-add`、`reduction-count`、`reduction-send` |
| 复用已有 NVLS 数据通路 | 归约面板中，白底标出复用的分配、累加和判定节点 | `box()` 和 `decision()` 的 `color="white"` |

## 可迁移改造点 / Adaptation Guide

- 在 `load_module()` 和 `reduction_module()` 中替换动作、判定和条件文字，并更新传给 `arrows()` 的折线路径。保留两侧共有步骤的水平对齐。
- 修改完成条件时，同步更新判断节点、出边标签及后续动作。例如将参与 GPU 数改为分片数时，需要同时核对计数起点与释放条件。
- 在 `LAYOUT` 调整画布、分区和菱形尺寸，在 `PALETTE`、`FONTS` 调整配色与字级。长文本可在 `box()` 的行列表中拆行，逐行设置锚点与基线，并相应调整盒子边界。

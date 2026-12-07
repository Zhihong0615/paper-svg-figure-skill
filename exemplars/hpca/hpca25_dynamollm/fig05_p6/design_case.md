# 按请求类型分池的分层控制架构 / Hierarchical control with per-request-type pools

**出处 / Source**　*DynamoLLM: Designing LLM Inference Clusters for Performance and Energy Efficiency*, HPCA 2025, Fig. 5, p. 6.

**原图图注 / Caption**　“Fig. 5: DynamoLLM architecture: a hierarchy of controllers with cluster resources split into per request-type pools.”

**复现指标 / Fidelity**　以给定的 2110 × 606 裁图为基准，保留顶部裁切。最终 ink_iou 为 **0.9541**，mae 为 **3.23**，94.82% 的像素在每个 RGB 通道上的误差均不超过 15。

## 适用原文场景 / When to Use

当段落同时回答「资源如何按工作负载分组」和「哪一级控制器负责哪项配置」时，可采用这一构图。DynamoLLM 面对请求类型和负载的变化，将实例按请求类型分池。读者沿实线自上而下识别管理层级，再沿带文字的虚线箭头找到具体的调节对象。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 集群缓存模型权重，加速实例扩容 | 左上紫色存储容器中的 Weights 槽位，旁列 Profile | `cluster()` |
| 集群、资源池、实例三级控制 | 顶部灰色控制区经实线分支连接橙色池管理器，再向下连接绿色实例管理器 | `cluster()`、`hierarchy-connections` 组、`LAYOUT["managers"]` |
| 不同请求类型拥有独立实例池 | 深蓝虚线框圈定 SS、MM、LL 三个池。MM 池展开多个实例，省略号表示重复结构 | `LAYOUT["pools"]`、`LAYOUT["instances"]`、`LAYOUT["devices"]` |
| 控制器依据性能与能耗特性作决策 | 池管理器和展开的 LL 实例管理器中均有浅色 Profile 内框，交叉曲线表示性能与能耗的关系 | `profile()` |
| 集群选择实例数，池选择模型并行度，实例选择 GPU 频率 | 三条黑色虚线箭头分别指向实例池边界、左侧 GPU 组和右侧 GPU 组 | `configuration-decisions` 组、`gpu_card()` |

## 可迁移改造点 / Adaptation Guide

- **改变资源分类**　编辑 `LAYOUT["pools"]` 中的池名、边框和标题坐标。同步调整 `managers`、`instances` 和 `devices` 的条目，决定哪个池展开细节。
- **改变控制逻辑**　在 `draw()` 的 `hierarchy-connections` 组调整实线分支，在 `configuration-decisions` 组替换动作文字并移动箭头终点。将箭头落在实际受控的资源上。
- **改变设备或指标**　用 `gpu_card()` 统一替换设备图标，用 `profile()` 修改指标文字和示意曲线。曲线没有数值刻度，适合表达决策依据。
- **改变版式**　用 `PALETTE`、`FONTS` 和 `LAYOUT` 中的 `font_size`、`dash`、`canvas` 控制视觉样式。`crop_top` 对应此次参考图的裁切位置。

# 双阶段注意力流水时序图 · Decode and prefill attention schedules

**论文来源 / Source**　Jindong Li 等，*Hummingbird+: Advancing FPGA-based LLM Deployment from Research Prototype to Edge Product*，FPGA 2026，图 4，DOI 10.1145/3748173.3779189。

**原图图注 / Caption**　“Figure 4: Attention dataflow during prefill and decode stage.”

**复现指标 / Fidelity**　2140 × 351 px，ink_iou **0.9293**，mae **4.25**。字体采用 Inter 近似原图字形。

## 适用原文场景 / When to Use

当段落比较同一注意力层在逐 token 解码与批量 prefill 中如何调度时，可将两个阶段并排，共用模块顺序和颜色。读者可以沿横轴看一个头组何时切换，也可以沿纵向箭头追踪一次计算如何从矩阵乘法进入两步 softmax。引文另提及 MLP 的 MoE 数据流，本图聚焦 GQA 注意力层。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 概念 | 图中读法 | Python 实现 |
|---|---|---|
| Decode 与 prefill | 左右底板各有阶段标题。纵轴列出硬件模块，横轴表示时钟周期 | `decode()`、`prefill()` |
| GQA 的 K/V 共享 | 解码面板在 K0、V0 后连续放置 Q0–Q3，用双向箭头标出四头范围；Q4 开启下一组 | `timeline()`、`arrow()` |
| 四个 token 处理器 | 错位叠放的矩形表示并行处理器。预填充面板在单头范围内展开长条任务 | `stack()` |
| 注意力计算依赖 | 淡蓝色归一化任务后接粉色第一步 softmax 和杏色第二步 softmax。弯箭头连接两步 | `stack()`、`flow()`、`LABELS` |
| K/V 分块与延迟隐藏 | 斜纹时隙对应右侧说明中的 K/V 分块，指示下一批数据进入流水的位置 | `box()` 的 `chunk` 填充 |
| Prefill 的因果可见范围 | 每个处理器均有历史块。后续四格中，蓝格逐行增加，粉色 Discard 格逐行减少 | `processor-cache-allocation` 分组 |

## 可迁移改造点 / Adaptation Guide

- 改头组大小时，同步调整 `decode()` 中的操作序列、归一化块数和跨度箭头，并在 `LABELS` 更新 Q 编号与头数。
- 改 token 并行度时，调整 `stack()` 的平面坐标列表，以及 `LAYOUT['processor_rows']` 和每行缓存格数，使堆叠深度与右侧处理器分配一致。
- 换硬件模块或周期尺度时，编辑两面板的分隔线、任务坐标和 `LAYOUT` 的时隙尺寸，再移动对应文字基线。用 `PALETTE` 和 `FONTS` 统一配色和字体。

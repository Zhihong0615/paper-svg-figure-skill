# SPIMOE · 双分支算法与硬件协同设计图

**Archetype** — Algorithm–architecture co-design overview。三层分别交代算子如何拆分、各分支利用哪一种稀疏性，以及谁负责执行。黄色贯穿 Attention 与 SRAM-PIM，绿色贯穿专家路由与 HBM-PIM。

**论文**　*SPIMOE: Exploiting Hybrid Sparsity for Reasoning MoE Inference on Heterogeneous PIM Architectures*，ICCAD 2026，第 3 页。  
**Caption**　“Figure 5: Overview of SPIMOE framework.”  
**复刻指标**　938 × 1127 px，`ink_iou = 0.9980`，`mae = 4.12`。

## 适用原文场景 · When to Use

当一段原文同时提出算子拆分、各分支的优化机制和异构执行分工时，读者需要追踪同一个算子从模型层到硬件层的去向。本例中的 Attention–FFN Disaggregation 将 Attention 交给 SRAM-PIM，将 QKV 投影和专家 FFN 交给 HBM-PIM。图中右侧用 MoE FFN 标出专家分支，QKV 的归属由正文补充。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 论文或原图中的概念 | 视觉编码 | 对应绘图函数 |
|---|---|---|
| 长推理序列经过 MoE Transformer 层 | 顶部串联 Input、Attention、MoE FFN、Output，重复的暖色 think 框在蓝色 answer 框前结束 | `reasoning()` |
| 块稀疏 Attention 与物理 KV 缓存驱逐 | 上条带区分 Sink、Top-K、Local Window，下条带在保留区之间用红叉标出被驱逐块 | `sparse_attention()` |
| 自适应专家路由依赖阶段和层深 | Think/Answer 两行与浅层至深层三列交叉表示系数，虚线框和 Boost 箭头标出被调整的专家分数 | `routing()` |
| Attention 和专家计算分别映射至异构 PIM | 模型算子、算法面板和硬件标题沿用同色，竖向箭头旁标出计算与缓存缩减、专家剪枝和映射关系 | `build()`、`sram()`、`hbm()` |
| 静态专家放置与动态子批次调度 | 左下两行色块表示专家放置，右下将各子批次的 Attn/MoE 色块成对错开，横向箭头给出流水方向 | `mapping_and_schedule()` |

## 可迁移改造点 · Adaptation Guide

- **换任务**　修改 `reasoning()` 中的算子框和 token 序列。在 `PALETTE` 中统一调整分支配色。
- **换机制**　在 `sparse_attention()` 中改块类型和驱逐位置，在 `routing()` 中改系数矩阵与分数节点。矩阵行列变化时同步调整行列标签。
- **换硬件或调度策略**　复用 `hardware_panel()`，在 `sram()` 和 `hbm()` 中替换内部硬件符号。在 `mapping_and_schedule()` 中调整专家网格、子批次数及阶段顺序。
- **换版面**　`LAYOUT` 定义画布和主要面板边界，`FONTS` 定义字体。移动面板时一起平移相应 SVG 语义组，并在 `build()` 中更新跨组连线端点。

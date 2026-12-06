# 设计例：多组雷达维度对比图 (Multi-Panel Qualitative Radar Comparison)

- **出处论文**：Hummingbird+: Advancing FPGA-based LLM Deployment (ACM/SIGDA FPGA 2026)
- **原图文件**：`target.png`
- **复刻源码**：`draw.py` → `replica.svg`
- **1:1 验收指标**：`ink_iou = 0.977`，`MAE = 2.15`，`pixel_match(≤30) = 97.69%`

## 1. 原文图注 (Caption)
> Figure 2: Radar chart of advantages of various accelerators.

## 2. 原文核心论述摘录 (Paper Prose)
Most prior FPGA LLM accelerators focus on large, high-end HBM FPGAs rather than deployable edge solutions. Comparing prior work groups (`FlightLLM/EdgeLLM/AccLLM`, `ChatOPU/LoopLynx/Chen et al.`, `Li et al./Hummingbird`, `TeLLMe/Xiang et al.`) against `Hummingbird+` across four dimensions: A: Supported LLM Quality, B: Decode Speed, C: Prefill Speed, D: Cost Efficiency.

## 3. 适用场景 (When to Use)
Introduction 或 Related Work 中，需要把本文方案与 3–5 类已有工作在 4–6 个核心指标上做直观定性/定量全景对比时。

## 4. 原文语义 → 视觉元素映射 (Text-to-Visual Mapping)
| 原文要表达的语义 | 对应的视觉设计手法 |
| :--- | :--- |
| 多类工作横向对比而不互相遮挡 | 不把 5 条线叠在同一个雷达图里，而是横向并排 5 个小菱形雷达图（Small Multiples） |
| 维度说明不重复占空间 | 把 `A/B/C/D` 四个维度的完整斜体说明巧妙插在相邻雷达图的上方缝隙中 |
| 能力强弱视觉聚焦 | 同心浅蓝多层菱形背景 + 细虚线轮廓多边形，一眼看出本文方案（最左）覆盖面积最均衡 |

## 5. 迁移到自己论文的改造指南
修改 `draw.py` 中的 `PROFILES` 字典（每组 4 个 0–1 评分）和维度/论文名称即可秒换为自己的对比雷达图。

# 设计例：稀疏标注矩阵热力图 (Annotated Sparse Coverage Heatmap)

- **出处论文**：Finding and Understanding Bugs in FPGA Place-and-Route Engines (ACM/SIGDA FPGA 2026)
- **原图文件**：`target.png`
- **复刻源码**：`draw.py` → `replica.svg`
- **1:1 验收指标**：`ink_iou = 0.9768`，`MAE = 2.55`，`pixel_match(≤30) = 97.7%`

## 1. 原文图注 (Caption)
> Figure 5: A heatmap showing which optimisations in which stages our testing campaign covered. Grey: the optimisation does not run in this stage. Red–green: how many times, in total, the optimisation was applied.

## 2. 原文核心论述摘录 (Paper Prose)
Each column corresponds to one of the five stages in Vivado P&R, and each row corresponds to an optimisation. A grey cell indicates that this optimisation is not applicable in this stage. In all other cells, we record how many times the optimisation was covered, using a red–green colour scale.

## 3. 适用场景 (When to Use)
需要展示“阶段 × 模块/优化项”的稀疏覆盖矩阵、频次分布、消融支持情况或瓶颈热点分布时。

## 4. 原文语义 → 视觉元素映射 (Text-to-Visual Mapping)
| 原文要表达的语义 | 对应的视觉设计手法 |
| :--- | :--- |
| 不适用 (N/A) vs 0 次 vs 高频覆盖 | 三态语义色：浅灰=不适用、红=0（未覆盖盲区）、橙/黄绿/深绿=覆盖次数递增 |
| 长列名不拥挤 | 顶部列标签垂直旋转 `-90°` + 等宽字体；左上角用 `Stage →` 和 `Optimisation ↓` 双方向箭头标明维度 |
| 数值可读性自适应 | 深色格（红/深绿）用白字，浅色格（橙/黄绿/浅绿）用黑字，保证高对比度 |

## 5. 迁移到自己论文的改造指南
直接修改 `draw.py` 中的 `STAGES`、`ROWS`（稀疏字典）与 `VALUE_COLORS` 即可复用于任意实验覆盖/热点矩阵图。

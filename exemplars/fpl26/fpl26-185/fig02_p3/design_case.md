# 设计例：硬件位宽/DSP 打包示意图 (Bit-Level Hardware Packing Diagram)

- **出处论文**：FPL 2026 (fpl26-185)
- **原图文件**：`target.png`
- **复刻源码**：`draw.py` → `replica.svg`
- **1:1 验收指标**：`ink_iou = 0.9506`，`MAE = 3.01`，`pixel_match(≤30) = 97.27%`

## 1. 原文图注 (Caption)
> Fig. 2: Illustrations of multiplier packing with 2b, 3b, or 4b operands packed into an 18b input multiplied with a shared operand. The resulting products are extracted from the 36b multiplier output. An appropriately sized padding is introduced between packed operands such that their corresponding outputs do not overlap in the final result.

## 2. 原文核心论述摘录 (Paper Prose)
MXFP elementwise multiplications reduce to narrow unsigned fixed-point significand multiplications packed into an 18×18 DSP multiplier. Multiple narrow operands (`A, B, C, ...`) are packed into one 18b input with zero-padding bits between them and multiplied by a shared operand `S`; non-overlapping partial products (`A×S, B×S, ...`) are then sliced directly from the 36b output.

## 3. 适用场景 (When to Use)
原文解释低比特量化、DSP 位宽打包、SIMD 乘法拼接、零填充防进位溢出或位域切片机制时。

## 4. 原文语义 → 视觉元素映射 (Text-to-Visual Mapping)
| 原文要表达的语义 | 对应的视觉设计手法 |
| :--- | :--- |
| 多种位宽模式对比 (E2M1 / E5M2 / E4M3) | 纵向堆叠 3 个等宽矩形子面板，左侧标注格式名与尾数位结构圆圈 `1 M M` |
| 独立操作数 vs 零填充位 | 每个打包操作数用高饱和色圆点（粉/红/蓝/绿/橙），零填充位统一用浅灰无边框圆点 |
| 乘法运算与输出位域对应 | 竖式乘法横线 + 乘号 `×`，下方 36b 输出行用同色带中横线的圆点精准对齐各乘积段 `A×S` |

## 5. 迁移到自己论文的改造指南
在 `draw.py` 中调整每行 bit 数、颜色组范围与位宽标注（如 `18b`/`36b` 改为 `27b`/`45b`），即可复用于任意 DSP/SIMD 打包图。

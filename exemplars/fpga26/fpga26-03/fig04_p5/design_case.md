# 设计例：多曲线参数敏感性折线图 (Multi-Series Parameter Sweep Line Plot)

- **出处论文**：Finding and Understanding Bugs in FPGA Place-and-Route Engines (ACM/SIGDA FPGA 2026)
- **原图文件**：`target.png`
- **复刻源码**：`draw.py` → `replica.svg`
- **1:1 验收指标**：`ink_iou = 0.8641`，`MAE = 3.1`，`pixel_match(≤30) = 97.34%`

## 1. 原文图注 (Caption)
> Figure 4: How our tunable parameters affect the number of unique optimisation combinations covered

## 2. 原文核心论述摘录 (Paper Prose)
Figure 4 shows how each of FUZNET's main tunable parameters influences the number of unique optimisation combinations. The range of each parameter is normalised to [0, 1] so all five sensitivity curves can be compared on a single shared x-axis.

## 3. 适用场景 (When to Use)
Evaluation 章节中做超参数扫描（sensitivity study）、归一化对比多组配置随单一变量变化趋势时。

## 4. 原文语义 → 视觉元素映射 (Text-to-Visual Mapping)
| 原文要表达的语义 | 对应的视觉设计手法 |
| :--- | :--- |
| 5 条不同量纲参数同图对比 | 横轴统一归一化到 `[0, 1]`，纵轴共享核心评估指标 |
| 色盲友好且黑白打印可区分 | 高区分度 5 色 + 5 种不同空心/线型标记点（`×`、`|`、`△`、`□`、`○`） |
| 紧凑图内图例 | 带细黑边框的白底图例嵌在右下角空白区，使用等宽字体突出参数代码名 |

## 5. 迁移到自己论文的改造指南
替换 `draw.py` 中的曲线数据点、图例名与坐标轴范围即可直接生成顶会风格敏感性曲线 SVG。

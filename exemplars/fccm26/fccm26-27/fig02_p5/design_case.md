# 设计例：嵌套式编译/系统流水线图 (Nested Compiler & System Pipeline with API Card)

- **出处论文**：AIE4ML (IEEE FCCM 2026)
- **原图文件**：`target.png`
- **复刻源码**：`draw.py` → `replica.svg`
- **1:1 验收指标**：`ink_iou = 0.9894`，`MAE = 2.5`，`pixel_match(≤30) = 96.88%`

## 1. 原文图注 (Caption)
> Fig. 2. Overview of the AIE4ML compilation pipeline. A high-level network is parsed with hls4ml and then lowered into an AIE-specific intermediate representation (IR), processed by a sequence of passes that resolve quantization, tiling, packing, graph connectivity, placement, and finally emitted as an optimized AIE project ready for build or simulation.

## 2. 原文核心论述摘录 (Paper Prose)
The AIE4ML framework is based on a structured compilation pipeline, which progressively lowers a high-level neural network down to a fully resolved, device-aware AIE firmware. Users interact via a Python API (`.compile()`, `.predict()`, `.analyze()`), feeding a high-level model, target device part, and configuration dictionary into the frontend, core lowering & AIE-specific passes, and backend writer that emits a buildable AIE project.

## 3. 适用场景 (When to Use)
原文介绍端到端工具链、编译器 IR 降级 Pass、输入配置、用户 API 及最终代码生成产物时。

## 4. 原文语义 → 视觉元素映射 (Text-to-Visual Mapping)
| 原文要表达的语义 | 对应的视觉设计手法 |
| :--- | :--- |
| 多路外部输入汇聚 (Model + Device + Config) | 顶部 3 个深灰矩形框通过汇流折线箭头进入核心前端 |
| 系统层级包含关系 (Framework ⊃ Core ⊃ Passes) | 三层嵌套圆角容器（浅紫 → 浅灰 → 深紫列表框），视觉层次一眼清晰 |
| 有序编译 Pass 列表 | 单框内编号列表 `1) Quantization → ...` 到 `5) Placement → ...`，节省纵向空间 |
| 用户交互接口与输出工程 | 右侧放带语法高亮的折角虚线代码卡片 (`USER API`)，用双向箭头连接到 `AIE project` 产物框 |

## 5. 迁移到自己论文的改造指南
修改顶部输入框、Pass 列表条目、`USER API` 代码行与 `PALETTE`，可直接用于任何 HLS/MLIR/EDA 编译器框架图。

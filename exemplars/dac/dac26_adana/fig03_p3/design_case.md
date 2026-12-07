# 双网格独立平移 · Independent grid shifts

**论文**　《Adana: Accelerating Large Language Models via Adaptive Nonuniform Asymmetric Quantization》，DAC 2026，图 3。

**原图注**　“Figure 3: Overview of the formulation of the 3-bit Adana numeric type.”

**复刻指标**　1041 × 516 px，ink_iou = 0.9180，mae = 3.75。

## 适用原文场景 · When to use

当段落要解释“局部精度放在哪里”和“整体值域覆盖哪里”可以独立调节时，适合用这组并列数轴。读者先在左图追踪同一条基础网格上的加密区，再沿虚线进入右图，观察选定配置随零点变化而整体平移。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文概念 | 读图线索 | Python 编码 |
|---|---|---|
| 3 bit 对应 8 个量化点，示例含 6 个整数点、2 个分数点 | 每行均有 6 条灰刻度和 2 条蓝刻度，点数在移动中守恒 | `strip()`、`points`、`window_intervals` |
| 高分辨率网格可扫过整个基础网格，跟随分布峰值 | 左侧四行的 0–5 端点对齐，粉色窗口及蓝色半整数逐行右移一格 | `peak_offsets`、`fraction()` |
| 选定一个局部加密位置，观察另一项调节 | 黑框选中 1.5、2.5 所在行，两条虚线将其连到右图 | `selected`、`detail-connectors` |
| 基础网格适配非对称值域 | 右侧自上而下，零点 Z 从 3 降到 0，覆盖范围由 [−3, 2] 移至 [0, 5]，蓝刻度在窗口内的相对位置固定 | `range_origins`、`axes()`、共用的 `strip()` |

## 可迁移改造点 · Adaptation guide

- **更换演示状态**　编辑 `LAYOUT["peak_offsets"]` 定义窗口位置，用 `selected` 选定右图展开的那一行。调整 `range_origins` 设置各行左端点。
- **更换数制**　同步调整 `points`、`window_intervals` 及窗内刻度公式，使每行总点数符合新的位宽。超出本图的 0–5 数字范围时，扩充字形度量和 `axes()` 标签。
- **更换版式**　用 `pitch`、两组原点和行距调节刻度与行的位置，再对齐面板边框、坐标轴与虚线。颜色由 `PALETTE` 控制。改写 `CAPTIONS` 后同步调整 `caption_positions` 的字符位置。

# 共享资源展开对照图 / Resource-sharing comparison

**来源 · Source**　HACE: HLS-Tool-Agnostic CDFG Extraction from RTL Designs，FPGA 2026，Figure 5。

**原图题注 · Caption**　“Figure 5: Resource sharing handling in HACE: the original circuit with sharing (a) and the result of HACE (b).”

**复刻指标 · Final metrics**　491 × 363 px，`ink_iou = 0.9418`，`mae = 1.95`。

## 适用原文场景 / When to Use

当段落解释如何从复用同一硬件资源的 RTL 电路中恢复不同的运算路径时，可以并排画出共享电路和展开后的图。读者沿同名输入即可核对变化。例如，左图中 a、c 接入同一个橙色节点，右图中 a 与 b 汇入一个加法节点，c 与 d 汇入另一个。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 题注意义与图中证据 | 视觉编码 | Python 实现 |
|---|---|---|
| 原始电路共享加法资源 | 左图两组输入汇入同一个黑圈“+”，经同一个蓝色“=”节点后分叉 | `sharing()`、`arrow()` |
| HACE 展开后的运算路径 | 右图并列 a/b 和 c/d 两条链，每条链都有一个“+”和独立的下游节点 | `BRANCHES`、`branch()` |
| 两幅图中对应的操作与状态 | 橙、蓝、绿描边标识输入端、中间层和输出端。红色状态编号紧邻对应节点，复用处纵向叠放 | `operation()`、`PALETTE`、`SHARED_STATES` |
| 变换前后的阅读顺序 | 竖向点线分隔两个面板，底部面板名与题注中的 (a)、(b) 对应 | `LAYOUT["divider"]`、`label()` |

## 可迁移改造点 / Adaptation Guide

- 更换实例时，先在 `BRANCHES` 中更新展开后的输入对及四个状态编号，再在 `sharing()` 中调整共享侧的连线和输入顺序，用 `SHARED_STATES` 定位红色编号。
- 改变运算种类时，修改 `operation()` 的 `symbol` 参数。链的层数有变化时，在 `branch()` 中一并修改节点和箭头端点。
- 增加并列分支时，用 `LAYOUT` 的 `branch_spacing` 和 `width` 留出空间，并移动右侧面板名使其居中。`PALETTE` 和 `FONTS` 控制颜色和字体。

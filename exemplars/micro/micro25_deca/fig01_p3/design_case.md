# 离线压缩与在线解压的权重数据流 · Weight compression and decompression

**论文**　*DECA: A Near-Core LLM Decompression Accelerator Grounded on a 3D Roofline Model*，MICRO 2025，第 3 页。  
**图注**　“Figure 1: Weight offline compression and online decompression.”  
**复现质量**　1012 × 828 px，ink_iou = 0.8898，mae = 3.43。指标覆盖完整截图，包括右侧可见的 Figure 2 代码和图注片段。

## 适用原文场景 · When to Use

当段落需要解释「权重可预先压缩，但计算前必须在线解压，因此解压可能影响性能」时，可沿一个小矩阵追踪数值和位置。让离线流程向下写入内存，让在线流程从内存向上进入计算单元，读者就能看出哪些工作发生在运行时。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 概念 | 视觉编码 | Python 实现 |
|---|---|---|
| 离线量化权重 | 同一组 a–d 保持原位。蓝色 BF16 网格变为黄色窄网格，双向箭头标出位宽从 16 变为 Q | `WEIGHTS`、`grid()`、`dimension()` |
| 稀疏格式同时编码数值和位置 | 橙色数组按行收集非零值，旁边的 3 × 3 位图用 1 标记原位置 | `sparse_pair()` 从同一矩阵生成数组和位图 |
| 离线结果供运行时读取 | 底部 MEMORY 框横跨两列，写入箭头向下，读取路径向上 | `offline-compression`、`shared-memory`、`online-decompression` 三个 SVG 组 |
| 在线解压位于计算路径 | 压缩表示经过虚线解压框，恢复稠密权重块，再与激活一起送入 TMUL Engine | `workflow()`、`restored-bf16` 组 |

## 可迁移改造点 · Adaptation Guide

- 在 `WEIGHTS` 中换入新样例。保留前后矩阵中的元素标识，即可逐格核对位图与重建结果。
- 在 `LAYOUT` 中调整网格原点、单元宽度和行高。改变矩阵尺寸时，在 `workflow()` 和 `sparse_pair()` 中同步移动箭头、位宽标注和标签。
- 在 `PALETTE` 中修改各数据表示的颜色。用 `FONTS` 和 `LABEL_TYPE` 调整字体及标题宽度。
- 单独复用 Figure 1 时，调用 `workflow()` 并收紧画布。右侧相邻图由独立的 `listing()` 绘制，代码内容由 `CODE` 控制。

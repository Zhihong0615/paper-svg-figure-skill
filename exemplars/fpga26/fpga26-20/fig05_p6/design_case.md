# 并行访存架构与传输字布局 / Parallel memory paths and packed-word layout

TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs，FPGA 2026，图 5。对应正文 §3.4.3 “Off-chip DDR Weight Transfer”。

> Figure 5: The WBMU and AXI data packing strategy. The green arrows denote the connection to the weight access, and the yellow arrows are connected to the weight load module.

以 1035 × 837 像素渲染验证，ink_iou = **0.9816**，mae = **2.79**。

## 适用原文场景 / When to use

当段落同时解释“一拍能搬多少数据”和“每拍搬来的数据如何存取”时，可把接口拓扑与单次传输的字段布局放在同一张图中。本文的三个 HP 端口各传输 256 位，合计每拍 768 位。左侧把这 768 位展开为索引向量、填充和一个 FP16 RMSNorm 权重，右侧用读写路径说明这些数据如何进入片上存储并服务计算引擎。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 图中如何读 | 生成代码 |
|---|---|---|
| HP0、HP1、HP3 并行传输 | 三行保留端口编号，穿过 AXI SMC 后各对应一个 AXI DATA 框 | `LAYOUT["axi_channels"]`、`draw_channels()` |
| 一次传输合计 768 位 | 竖直尺寸线以 “256 x 3 bit” 标出整字宽度；分层矩形区分索引、零填充和 FP16 权重 | `draw_packing()` |
| 每个索引向量包含 T 个索引，每个索引占 B_idx 位 | 左侧大括号标示向量位数；顶部展开一个三值组，用 G 和位宽公式连接编码前后的表示 | `ternary-index-detail`、`LAYOUT["ternary_group"]` |
| Weight Load 与 Weight Access 承担不同访存职责 | 蓝色 WBMU 内嵌两个模块，黄色箭头标出加载路径，绿色箭头标出访问路径；双端口 URAM 让箭头落到具体端口上 | `draw_engine()`、`draw_memory()`、`weight-transfer-paths` |
| 同一传输携带 RMSNorm 权重，计算使用三值权重 | 上方分别画出 RMS Weight Buf 和 TLMM Engine，并沿用对应路径的颜色 | `weight-consumers`、`PALETTE` |

## 可迁移改造点 / Adaptation guide

- **换端口或存储体**时，编辑 `LAYOUT["axi_channels"]` 和 `LAYOUT["ram_banks"]`。在 `main()` 同步移动总线端点，在 `draw_channels()` 对齐通道标签。
- **换打包格式**时，编辑 `LAYOUT["index_rows"]` 及 `draw_packing()` 中的字段、位宽公式和括号范围。重复行与省略号表示向量序列，实际可装入的向量数应由新设计的总位宽和字段位宽计算。
- **换读写模块或数据类型**时，修改 `LAYOUT` 中的模块外框和 `draw_engine()` 中的名称，并在 `PALETTE` 统一调整路径颜色。读写方向由 `arrow()` 的点序决定。

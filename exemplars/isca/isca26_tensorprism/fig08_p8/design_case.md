# 从系统到算子的数据通路展开图 · Accelerator architecture with nested detail views

**论文**　*TensorPrism: Rethinking Sparse High-Order Tensor Acceleration via Co-Occurrence Graph*，ISCA 2026，图 8。

**Caption**　“Fig. 8. An overview of TensorPrism accelerator design, which includes processing element (PE) architecture, co-occurrence graph (CoG) scheduler, contraction engine, and weight computation unit.”

**复刻结果**　1947 × 639 px，ink_iou = 0.9988，mae = 3.97。

## 适用原文场景 · When to Use

当一段架构描述既要交代数据从哪里来，又要解释工作如何分配以及算子内部如何复用数据时，可用这一图式。左侧建立主机、片外存储和全局缓冲区的关系，中间用一个代表性 PE 展开执行流水线，右侧分别解释调度决策与乘加过程。读者可以从一个具体的收缩引擎沿虚线找到它的内部实现。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 论文中的机制 | 图中如何读出该机制 | Python 实现 |
|---|---|---|
| 主机请求被编译、跟踪并分发，DRAM 通过控制器连接芯片 | 左上顺序排列两个 dispatcher 和指令缓冲区，左下单列主机、DRAM 与控制器 | `host_and_task_controller` |
| GLB 保存张量、图元数据、稠密数据和输出 | 同一外框内分列四个黄色缓冲区，双向宽箭头经交叉开关连向 PE | `global_buffer`、`crossbar`、`system_links` |
| 16 个 PE 各含 8 组收缩流水线 | 错位外框配 X16 表示 PE 数量，每列自上而下经过取数、收缩、IR 缓冲、地址生成和提交，列间省略号配 X8 | `pe_frames`、`PE_STAGES`、`processing_element` |
| 索引对出现频次参与图权重计算 | 从 Weight Comp. Unit 引出虚线，右上面板展开坐标解析、维度对选择、索引缓存和哈希计数 | `weight_calculator` |
| 分区决策权衡复用、通信和负载不均衡 | 调度器的 DMUX 向三个分析单元扇出，结果进入加法树，分区索引写入黄色缓冲区 | `graph_scheduler` |
| 多组 MAC 复用输入，控制器在运行时重新分配本地缓冲项 | Feed Unit 与寄存器文件提供操作数，乘法与累加用圆内符号表示，蓝色控制线连到 DMUX 并选择本地 bank | `front_mac_array`、`engine_io`、`Diagram.operator` |

## 可迁移改造点 · Adaptation Guide

- **更换流水线**　修改 `PE_STAGES` 中的框尺寸、文字基线偏移和各列原点，再在 `processing_element` 调整连线端点与重复倍数。
- **更换调度或计算策略**　在 `graph_scheduler` 中替换成本项与汇聚关系，在 `front_mac_array` 和 `rear_mac_array` 中修改运算符和 bank 分布。同步调整 `detail_leaders`，让虚线仍指向对应的源模块。
- **调整画布与风格**　`LAYOUT` 控制视口和箭头尺寸，`PALETTE` 与 `FONTS` 定义模块配色和字体。保留一致的颜色语义，使两级视图中的计算单元和缓冲区可以相互辨认。

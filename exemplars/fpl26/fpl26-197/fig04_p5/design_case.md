# 双通路共享状态的接收器架构 / Receiver with decoupled processing paths

**论文 / Source**　*Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs*, FPL 2026, Fig. 4.

**原图注 / Caption**　“Fig. 4: COMET Cache receiver architecture with decoupled packet processing and completion processing.”

**复现 / Fidelity**　1629 × 569 px · ink IoU **0.9845** · MAE **4.07**（0–255 RGB）。模块、连线和文字均可编辑。字形使用 Lato 匹配原图排印。

## 适用原文场景 / When to Use

当段落同时说明“每个包到达时更新哪些状态”和“完成一个条带时怎样读取状态并生成结果”，可用此图把两个触发时刻分开。读者沿上方更新路径辨认写入的索引，再沿下方请求和返回路径核对生成元数据所需的字段。并排的读写端口适合表达两类请求可并发访问片上存储。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应代码 |
|---|---|---|
| PSN 决定包所属路径和条带 | 橙色输入箭头进入 Path/Stripe Calc.，黑线将 Stripe、Path 送往 DeMux 和 eStripe 状态比较器 | `preprocessor()`、`interconnects()` |
| 把逐包更新与条带完成处理解耦 | 两个灰底虚线模块分别容纳计算逻辑。完成检查结果经折线进入 Completion Q，更新请求携带 Stripe & Path Bundle 进入另一队列 | `LAYOUT["panels"]`、`queue()`、`wire()` |
| 双读写端口支持并发访问组相联 BRAM | Data Manager 上下排列更新、读取两套队列与蓝色 FSM，各自以 rd、wr 箭头连接桃色存储块 | `memory()` 中的 `ports` |
| 根据已完成条带查询各路径的丢包计数 | 去程 Read Request 标出 Completed Stripe Number，回程 Read Response 标出按起始条带返回的逐路径计数 | `interconnects()`、`LABELS["interconnects"]` |
| 将返回的计数用于构造完成元数据中的丢包位图 | 响应队列向左送入 Drop Bitmap Generation FSM，蓝色输出箭头从 FSM 通向主机 | `completion()`、`interconnects()` |

## 可迁移改造点 / Adaptation Guide

- **模块与端口。** 用 `LAYOUT` 设置画布和三个区域的边界。在 `memory()` 的 `ports` 中修改每种请求的队列、FSM、存储块和总线高度。
- **消息与走线。** 先在 `LABELS` 里替换消息载荷及其基线坐标，再修改 `interconnects()` 的折点。一次往返应能看清请求索引、返回字段和接收模块。
- **视觉复用。** `PALETTE` 管理状态、控制逻辑、存储和外部 I/O 的颜色。`queue()`、`operator()` 与 `box()` 可复用在新的处理模块中。`FONTS` 与 `TYPE_METRICS` 控制字形及其间距。

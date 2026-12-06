# AIE 数据搬运模式对照图 · AIE data movement modes

**原型 / Archetype**　用一个双 tile 读操作示例和两行对齐的 NoC 路径图，对照三种数据搬运方式。

**来源 / Source**　*The Optimal, The Fast, and The Hybrid: Automatic Placement and Routing for AIE Arrays*，FCCM 2026，Fig. 2。

**原图注 / Caption**　“Fig. 2. Data movement types in AIE arrays: (a) shared memory access to read Input A; (b) circuit-switched and (c) packet-switched modes to transfer Output Results A and B through the NoC.”

**复现指标 / Fidelity**　821 × 1021 px，ink IoU **0.9811**，RGB MAE **3.59**（0–255）。

## 适用原文场景 / When to use

当段落需要解释“输入由谁读取，两个输出怎样到达目的存储器”时，可以沿箭头展示数据的起点、经过的端口和终点。若两种传输方式使用相同的物理拓扑，保持各列的位置一致，读者就能在同一位置比较独立通路与分组共享链路。此例的文字依据为图注。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 图注语义 | 图中如何读出 | 对应绘图代码 |
|---|---|---|
| (a) 通过共享存储读取 Input A | 金色 A 从左侧 tile 的 Mem 沿箭头到达右侧 tile 的 Core | `shared_memory()` |
| (b) 搬运输出 A、B | 金色 A 与绿色 B 从各自的 Mem 经 MM2S 发出，在接收端经 S2MM 写入 Mem | `lower_tile()`、`tile_routes()` |
| Circuit-switched mode | 中间与右侧交换机之间，B 走 East0 → West0，A 走 East1 → West1，两条箭头分别着色 | `network()`、`switch_ports()` |
| (c) Packet-switched mode | 数据块旁增加包头 H；圆形 AR 标示仲裁器。中间交换机的两个输入汇聚到 East0，A、B 分组共用通向 West0 的黑色链路 | `packet()`、`arbiter()`、`internal_routes()` |
| 跨面板识别端口与数据 | 粉红色表示输入端口，淡紫色表示输出端口；包头与载荷以字母和底色区分 | `legend()`、`PALETTE`、`token()` |

## 可迁移改造点 / Adaptation guide

- **改变版面**　修改 `LAYOUT` 中的列坐标、交换机顶边和分组模式行偏移，相应调整 `network()` 内跨列箭头的端点。
- **改变比较对象**　保留两行相同的源和目的 tile，在 `switch_ports()` 改端口集合，在 `internal_routes()` 改各模式的连接与仲裁位置。
- **改变包格式**　在 `packet()` 调整包头顺序或增加字段，并同步修改 `PALETTE` 和 `legend()`。字块大小由 `LAYOUT['unit']` 控制，相邻字块的位置应随之调整。

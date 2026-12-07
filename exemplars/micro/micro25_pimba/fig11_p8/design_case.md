# 多资源命令时序图 · Aligned command timeline

**论文出处**　*Pimba: A Processing-in-Memory Acceleration for Post-Transformer Large Language Model Serving*，MICRO 2025，图 11。

**图注 / Caption**　“Figure 11: Pimba command scheduling. For simplicity, we align C/A bus, data bus, and PIM.” 系统名按论文标题还原。

**复刻指标**　1019 × 309 px，ink_iou = 0.9505，mae = 3.14。

## 适用原文场景 (When to Use)

当段落解释“哪些等待窗口可以用来传输数据”时，可将命令发射、总线传输和计算画在同一时间轴上。本例中，连续 ACT4 之间有受时序约束的发射间隔，调度器利用其中的空档写入操作数。预充电启动后，调度器又利用其完成前的时间读取结果。沿同一横坐标向下读，可以看到命令何时发射，以及相关资源忙碌多久。

## 原文语义 → 视觉元素映射表 (Text-to-Visual Mapping)

| 原文概念 | 图中编码 | Python 参数 |
|---|---|---|
| ACT4 受激活时序约束 | 深绿六边形标出两次激活，上方双向箭头标出 t<sub>FAW</sub> 间隔 | `COMMANDS`、`TIMINGS` |
| REG_WRITE 利用发射空档传送操作数 | 浅绿六边形表示写命令，Data Bus 上同色长条表示传输窗口 | `COMMANDS`、`INTERVALS` |
| PIM 执行计算 | 蓝紫色 COMP 命令与 PIM 行的连续计算区间对齐 | `PALETTE["COMP"]`、`INTERVALS` |
| 预充电期间读回结果 | 棕色 PRECHARGES 后出现浅米色 RESULT_READ，Data Bus 行同步标出读回窗口 | `COMMANDS`、`INTERVALS` |
| 命令间隔与资源空闲 | 短双向箭头标注 t<sub>CCD_L</sub>，虚线空槽和空白轨道保留时间位置 | `TIMINGS`、`COMMANDS` 中的 `None`、`LAYOUT["dash"]` |

## 可迁移改造点 (Adaptation Guide)

1. 在 `COMMANDS` 中排入新协议的发射序列，用 `None` 保留空槽。通过 `SLOT_WIDTH`、`ACTIVATION_GAP` 和 `BOUNDARIES` 调整时基、槽数及额外间距。
2. 在 `INTERVALS` 中按“资源、起始槽、结束槽、操作”指定占用期，结束槽取右侧边界。相同的边界索引使不同轨道上的事件纵向对齐。
3. 在 `TIMINGS` 中填写约束箭头的两个端点、下标与文字横坐标。新增操作时同步设置 `PALETTE` 和 `LEGEND`，使图例、命令及资源条共享颜色。
4. 用 `LAYOUT` 调整画幅和轨道间距，用 `FONTS` 调整字号。运行 `python3 draw.py` 即可重新生成 SVG。

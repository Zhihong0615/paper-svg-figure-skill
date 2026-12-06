# 跨基本块的条件依赖电路 · Conditional memory-dependency circuit

**论文来源 / Source**　*Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS*，FPGA ’26，图 8。

**原图图注 / Caption**

> Figure 8: General Circuit to Enforce a Potential Dependency. Example shown for 𝑁= 3. This circuit differs from that of Figure 5 in only one aspect: the tokens produced by the Pred Mem circuitry are delivered to the Succ Mem circuitry through a suppression and replication network implemented using fast token delivery [14].

**复刻指标 / Fidelity**　985 × 1049 px，ink_iou = 0.9711，mae = 2.27。

## 适用原文场景 / When to Use

当论文需要解释两个基本块执行次数可能不同时，后继访存如何取得相应的前驱完成令牌并检查地址依赖，可采用这一构图。沿纵向可读出令牌的生产、跨块传递和消费过程；沿横向可追踪每个候选地址的比较结果如何控制对应的 Skip 门。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图实现 |
|---|---|---|
| 前驱产生地址和完成令牌 | 上方从 pred addr 和 done 分出两组延迟链，蓝色圆点标出抽头 | `producer()`、`delay_banks`、`tap()` |
| FTD 根据执行条件抑制或复制令牌组 | 横贯画布的青色 FTD 模块置于两个基本块之间，各条通道上下对齐 | `LAYOUT["ftd"]`、SVG 组 `fast-token-delivery` |
| 三个候选地址需要检查 | 三个黄色 != 比较器各自接收一路前驱地址，并共享后继地址输入。实线上的 32 标记地址位宽 | `address_lanes`、`comparators`、`bus_width()` |
| 后继按比较结果处理完成令牌 | 每条 1 位比较结果线横向进入相应的交叉方框，完成令牌沿虚线纵向进入 | `skip_gates`、SVG 组 `token-suppression` |
| 后继访存等待所需输入就绪 | 紫色 JOIN 先汇合三路控制信号，再与 succ addr 汇合并进入 SUCC MEM | `consumer()` 中的两级 JOIN 与底部地址总线 |

## 可迁移改造点 / Adaptation Guide

- **改变通道数**时，联动调整 `LAYOUT` 中的 `address_lanes`、`token_lanes`、`delay_banks`、`comparators` 和 `skip_gates`。同步更新比较结果线的 `level`、位宽标签偏移、共享地址总线的分支以及分组框宽度。此例最右侧的零位宽通道回接左侧 JOIN。
- **改变地址或控制格式**时，在 `producer()` 和 `consumer()` 中更新 `bus_width()` 的数值、比较符号和节点名称。保持每个比较器与其控制的门一一对应。
- **调整版式**时，用 `LAYOUT["canvas"]` 和 `LAYOUT["ftd"]` 确定画布与基本块边界，并移动相应连线端点。`PALETTE` 和 `FONTS` 集中控制颜色与字体。

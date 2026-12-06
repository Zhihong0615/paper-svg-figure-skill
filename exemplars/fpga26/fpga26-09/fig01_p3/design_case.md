# 控制流重写对照图 · Control-flow rewrite comparison

**论文**　*EagerlyElastic: Correct-by-Construction Eager Execution in Dynamically-Scheduled HLS*，FPGA ’26，Figure 1。

**原图注 / Caption**

> Figure 1: Examples of eager execution across control flow, for if statements and do-while loops. Standard elastic circuits [7] already use commit-based control paths, and so eager execution is enabled through minor alterations (highlighted in gray, and discussed properly in Section 4) to the existing control paths, and without duplication of computational units. Eager execution produces a diverse design space, as many forms of eager execution can be enabled—eager execution can continue past a mux for all inputs (1C), or only for selected inputs (1D). Early loop re-entry can be eagerly executed multiple times (once in 2B, twice in 2C), increasing throughput each time, so long as the branch condition remains the bottleneck.

**复现指标**　1989 × 1687 px，ink IoU **0.9656**，MAE **1.49**（RGB，0–255）。

## 适用原文场景 · When to use

当段落需要解释“移动抑制器如何改变哪些运算可以提前执行”时，可把同一段程序的基准电路与几种重写结果并排。条件分支适合展示汇合点之后哪些路径能够提前执行，循环适合展示提前重入的次数，以及新增的控制逻辑。

## 原文语义 → 视觉元素 · Text-to-visual mapping

| 原文概念 | 图中的编码 | 对应代码 |
|---|---|---|
| 源程序与硬件运算的对应关系 | 左列给出 if 与 do-while 程序。绿色语句框对应电路内的加减、乘法、比较或存储单元 | `if_source`、`loop_source`、`PALETTE["operation"]` |
| 弹性单元通过握手通道交换令牌 | 黑色折线和箭头表示有向通道，Fork 复制令牌。循环的返回边绕过节点接回入口 | `Panel.wire`、`Panel.tip`、`Panel.node` |
| 谓词决定令牌是否沿分支继续 | Supp. 单元阻断令牌，谓词输入端的空心圆表示反相。比较 Supp. 与 Mux 的相对位置即可读出执行范围 | `Panel.bubble`、`circuit_1a` 至 `circuit_1d` |
| 两条路径或仅选定路径可越过汇合点提前执行 | 1C 的两个算术分支共享下移的抑制器，1D 保留一条分支上的抑制器。灰底圈出改动的控制逻辑 | `circuit_1c`、`circuit_1d`、`control_region` |
| 提前重入一次或两次 | 2B、2C 重复使用同一组运算单元，增加的控制块与反馈边支持更多迭代重叠。底部说明给出分支条件仍为瓶颈时的吞吐量变化 | `circuit_2a` 至 `circuit_2c` |

## 可迁移改造点 · Adaptation guide

1. 按源程序的控制流选择一行模板。在对应的 source 函数中替换表达式，再修改各 circuit 函数中的运算节点，保持软件与硬件标签一致。
2. 用 `Panel.node` 设置单元位置、名称和颜色。移动抑制器时，同时修改相连的 `wire` 路径、`tip` 顶点和反相端口 `bubble`，并更新灰色控制区域的范围。
3. 在 `LAYOUT` 中调整画布、标准节点尺寸和线宽，在 `PALETTE`、`FONTS` 中统一修改配色和字体。每个变体的图框与下方说明均在同名面板函数中定位。

# 访存依赖的四种实现 · Four ways to respect a memory dependence

**论文来源 / Source**　*Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS*，FPGA 2026，Figure 2。

**图注 / Caption**

> Figure 2: Respecting Memory Dependencies. (a) Naive, incorrect approach: connecting dependent memory operators directly to the memory controller may execute accesses in an incorrect order. (b) Classic LSQ-based approach: routing memory accesses through an LSQ ensures correct ordering and is the traditional solution we aim to improve upon. (c) Sequentialization via completion signals: an approach is to enforce ordering by gating the successor’s address with the predecessor’s completion signal; however, since the number of executions of predecessors and successors may not always match, fast token delivery (FTD) is required to prevent deadlocks. (d) Our proposed method: Similar to (c), but selectively skips waiting when possible; to determine whether the wait can be omitted, we dynamically compare the addresses of the two memory accesses.

**复现指标 / Fidelity**　1957 × 367 px，ink_iou = 0.9683，mae = 2.65。

## 适用原文场景 / When to Use

当论证围绕“后继操作何时可以安全执行”展开时，可把同一对操作和控制器重复画在每栏，只改变决定执行次序的线路。读者从 (a) 看出顺序为何可能出错，从 (b)、(c) 对照集中排队与等待完成信号的代价，再沿 (d) 的地址分支找到允许跳过等待的条件。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | 源码入口 |
|---|---|---|
| 前驱 P、后继 S 访问同一控制器 | 每栏以两个黑圆和灰色圆角框固定读图位置，相反方向的箭头区分往返路径 | `panel()`、`controller()` |
| (a) 直连可能乱序 | P、S 各自连到控制器，两者之间缺少约束执行顺序的连线 | `naive` 栏 |
| (b) 用 LSQ 保证顺序 | 青绿色竖框横截两组连接，两种访问都经过队列 | `load-store-queue` 组 |
| (c) 等待完成信号，执行次数不匹配时需避免死锁 | P 的完成信号经蓝色 FTD 云块到紫色 join，与后继地址汇合后送入 S | `sequential()`、`join_node()` |
| (d) 动态比较地址，选择等待或跳过 | 两条地址线分支至黄色区域内的“=?”，比较结果进入“seq / skip”，输出再连到 join | `selective()` |

## 可迁移改造点 / Adaptation Guide

- 修改 `PANELS` 中的栏标题、锚点和标题宽度。用 `LAYOUT` 统一设置算子高度与控制器尺寸。
- 替换控制机制时，沿用 `controller()` 与 `join_node()`，修改 `panel()` 的对应分支。移动 (c)、(d) 时，一并平移 `sequential()`、`selective()` 中以画布坐标定位的线路和节点。
- 用 `PALETTE` 调整角色色，用 `FONTS` 和 `CAPTION_ADVANCES` 调整字体与标题字距。运行 `python3 draw.py` 重新生成 SVG。

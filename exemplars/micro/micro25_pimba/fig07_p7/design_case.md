# 从执行阶段到存储布局 / Phase-to-bank architecture overview

**论文**　*Pimba: A Processing-in-Memory Acceleration for Post-Transformer Large Language Model Serving*，MICRO 2025，Figure 7。

**图注**　“Overview of the proposed Pimba system.” 此处依论文标题还原了文本提取时损坏的系统名。

**复刻结果**　2110 × 468 px，ink_iou = 0.9918，mae = 4.38，93.49% 的像素在各通道上与参考图相差不超过 15 个灰度级。

## 适用原文场景 / When to Use

当同一算子在不同执行阶段分配到不同硬件，而读者需要理解这种调度怎样落实到存储体和数据访问时，可采用此三联图。本文的 state update 在 prefill 阶段随其他算子运行于 GPU，在 generation 阶段转移到 PIM。并排画出相同的算子链，只改变其中一框的颜色，读者即可找到发生迁移的操作。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | Python 绘制位置 |
|---|---|---|
| Prefill 与 generation 连续处理用户请求 | token “your” 从第一条链末端折返回第二条链入口 | `system()` 的阶段列与折线 |
| 生成时卸载 state update，其他图示算子继续运行于 GPU | 两列共享 QKV Gen、State Update、FFN 的行位置；右列中间一框变绿，与 PIM kernel 同色 | `LAYOUT["phase_centers"]`、`PALETTE["gpu"]`、`PALETTE["pim"]` |
| 系统将工作分派给 GPU 与 PIM，并在两者间传递操作数和结果 | 编译器和运行时位于两个 kernel 上方，设备间用双向箭头表示交换 | `system()` 中的 `compiler-and-runtime` 组 |
| PIM 负责局部计算 | 用虚线放大 PIM，画出成对的 bank、row buffer 与 SPU，省略号代表中间重复的单元 | `architecture()`、`bank_column()` |
| State update 的存储布局与迭代计算 | 蓝绿分块把 bank 14/15 与 state 网格对应起来，红框标出当前处理区域，右侧乘、加及点积符号展示操作关系 | `state_grid()`、`iterations()` |

## 可迁移改造点 / Adaptation Guide

- **替换调度策略**时，修改 `system()` 的阶段名、算子行及填色，再同步修改 kernel 与设备标签。保留跨列行对齐，便于比较同一算子。
- **替换硬件组织**时，修改 `LAYOUT["bank_columns"]`、`bank_width` 与 `bank_column()` 的连接关系。只有当新架构仍包含同构重复单元时才保留省略号。
- **替换张量划分**时，修改 `LAYOUT["grid"]`、`state_grid()` 中的分块数、维度名与 `iterations()` 的算术连线。同步更新 `PALETTE` 中 bank 与网格的对应色，使读者能跨面板找到同一块数据。

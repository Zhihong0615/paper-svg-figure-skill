# 两类访存单元的伪代码与微架构对照 · Paired pseudocode and architecture

**论文 / Source**　*DX100: A Programmable Data Access Accelerator for Indirection*，ISCA 2025，图 3。

**原图注 / Caption**　“Figure 3: Stream and Indirect Access unit functionality and architecture.”

**复现指标 / Fidelity**　2080 × 452 px，ink_iou = 0.9450，mae = 4.18。可编辑文字使用 Liberation Mono 和 Nimbus Roman，剩余像素差异主要出现在字形和细线边缘。

## 适用原文场景 / When to Use

当论文同时解释“指令访问哪些地址”和“硬件如何组织这些请求”时，可将一段循环伪代码与其硬件实现紧邻放置。本文按“间接访问、流式访问”排列两组，使读者可以从索引的来源读到各单元需要维护的状态。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中编码 | 生成器位置 |
|---|---|---|
| 间接地址来自已驻留在 scratchpad 的索引 tile | (a) 先以绿色注释定义 TS1，再以黑色代码从 TS1 取出 idx。三种指令共用 BASE[idx]，行尾标注 ILD、IST、IRMW | `CODE["indirect-code"]` |
| 按 DRAM 行聚集地址、合并同列请求，并跨通道调度 | (b) Address Decoder、Row Table、Request Generator 同排相连，Word Table 位于 Row Table 上方 | `MODULES["indirect-unit"]`、`WIRES` |
| 流式访存以步长 S 遍历地址，TC 决定当前元素是否参与 | (c) 循环头给出 F、G、S，条件下的两行赋值以相反的数据传输方向区分 SLD 与 SST | `CODE["stream-code"]` |
| 跟踪未完成请求，在返回的缓存行中提取或更新字 | (d) Request Table 与 Address Generator 横向相连，并沿右列连接 Word Modifier 和 Interface | `MODULES["stream-unit"]`、`WIRES` |
| 两种单元连接同类片上存储与访存接口 | (b)(d) 顶端淡黄色 Scratchpad 和底端蓝灰色 Interface 形成共同的比较基准 | `PALETTE`、`architecture()` |

## 可迁移改造点 / Adaptation Guide

1. 在 `CODE` 中替换 tile 定义、循环头和读写语句。前导空格控制层级，`//` 后的注释自动着绿。
2. 在 `MODULES` 中编辑模块边界和标签基线，同时在 `WIRES` 中更新端点，使连接落在对应模块边缘。
3. 依据最长代码行和模块数量调整 `PANELS` 的面板边界及图题位置，再用 `LAYOUT` 设置画布、行距和字符间距。通过 `PALETTE` 与 `FONTS` 统一两组图的配色和字体。

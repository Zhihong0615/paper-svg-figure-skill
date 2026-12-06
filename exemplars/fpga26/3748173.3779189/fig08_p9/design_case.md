# 实物板卡与成本清单并置 · Board and bill of materials

**论文来源**　*Hummingbird+: Advancing FPGA-based LLM Deployment from Research Prototype to Edge Product*，FPGA ’26，第 9 页，图 8。[论文](https://doi.org/10.1145/3748173.3779189)

**原图题注**　“Figure 8: Bill of materials of customized platform.”

**复刻结果**　1038 × 444 px。Ink IoU **0.9408**，RGB MAE **13.62 / 255**。板卡采用可编辑矢量组件重绘，表面反光、元件丝印和标签微缩码为近似表现。

## 适用原文场景 · When to use

当段落同时讨论硬件选型和整机成本时，左侧俯视图交代器件的物理位置，右侧 BOM 让读者核算成本构成。本例中，两种 FPGA 共用同一组外围器件。读者可以直接核对更换芯片带来的 10 美元差价，也能从三个存储条目算出 70 美元的小计，理解仅降低计算芯片价格对整机成本的影响。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文中的概念或论据 | 图中编码 | Python / SVG 对应项 |
|---|---|---|
| 入门级 XCZU3EG 与 XCZU2CG 均可满足需求 | 两行备选芯片共用一个价格列，分别为 45 与 55 美元 | `ROWS[:2]`、`zynq-soc` |
| 板载 DDR4、SODIMM 与 SSD 合计占整机成本近半 | 左侧保留三者的封装与位置，右侧分别列出 20、33、17 美元 | `soldered-ddr4`、`sodimm-and-slot`、`m2-ssd` |
| 其余物料和 PCB/SMT 属于两种配置的共同开销 | 两项成本各列一次，加粗总计 150/160 美元对应前两行芯片的顺序 | `ROWS[2:]`、`bom()` |
| 芯片价格来自供应商采购，PCB/SMT 按 100 台一批估算 | 上标贴近对应物料名，横线下保留完整采购口径与批量假设 | `ROWS` 的上标字段、`NOTES`、`price-footnotes` |

## 可迁移改造点 · Adaptation guide

- **更换物料**时编辑 `ROWS` 中的名称、价格、文字基线、排版宽度和上标。`bom()` 将前两行作为备选配置，其余行作为共用成本，自动计算两个总价。
- **更换板卡**时在 `ports()`、`memory_module()`、`processor()`、`storage()` 中调整器件位置与封装。复用 `chip()`、`smd()` 和 `mounting()` 生成重复器件，颜色与材质由 `PALETTE` 和 `materials()` 控制。
- **修改版面**时调整 `LAYOUT`、行基线和 `bom()` 中的横线位置。原图的逐字定位存于 `PRINT_LAYOUT`。改排已有文字时清除相应记录即可使用 `fitted()` 的通用宽度适配。更新 `NOTES` 时同步检查脚注编号和换行。

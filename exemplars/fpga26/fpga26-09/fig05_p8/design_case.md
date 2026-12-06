# 带上下文条件的电路改写图谱 · Conditional circuit rewrites

**论文来源 / Source** — *EagerlyElastic: Correct-by-Construction Eager Execution in Dynamically-Scheduled HLS*, FPGA ’26, Figure 5, p. 8.

**原图注 / Caption** — “Figure 5: A selection of additional elastic circuit rewrites, which allow eager execution to continue past more examples of convergent control flow.”

**复刻指标 / Fidelity** — 1037 × 1226 px，ink_iou = 0.9598，mae = 2.15（RGB 通道值范围 0–255）。

## 适用原文场景 · When to Use

当论文声称一组局部改写能在特定条件下处理更复杂的控制流时，可用上下配对的子图展示每条规则。本文的难点是抑制器沿电路下移时遇到由第二个条件分支控制的汇合点。读者需要同时看清改写前后的连线，以及每条规则对输入的要求。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应实现 |
|---|---|---|
| 每种控制流情形需要各自的改写规则 | E–H 各含一对圆角框，粗向下箭头从原电路指向改写结果。框内细箭头表示有向信号连接。 | `LAYOUT["frames"]`、`Circuit.wire`、`rewrite-arrows` 组 |
| E、F 针对多出口循环 | 左栏对齐比较两条规则。E 将含 Mux 和 False 的网络化为 AND，F 的结果保留一个由 AND 控制的 Supp.。 | `rewrite_e`、`rewrite_f` |
| G、H 让提前执行越过无关条件分支的汇合点 | G 的紫色 Supp. 在下图移至橙色 Mux 之后。H 保留粉色反馈支路，下图分别画出两个 Mux。图下注明被越过的 Mux 是否提前执行。 | `rewrite_g`、`rewrite_h`、`controller`、`loop` |
| 规则的适用条件不同 | 粗体规则名下紧邻 Context 等式，如 E 的 `#A == #B` 与 F 的 `#A == #C`，字母与上方端口呼应。 | `Circuit.ports`、`NOTES` |
| F 与 G 扩大 D 的适用范围，使多出口循环也能提前执行循环重入 | 右下方用虚线隔出跨规则说明。 | `FOOTNOTE`、`section-dividers` 组 |

## 可迁移改造点 · Adaptation Guide

- **替换规则**：先在 `LAYOUT["frames"]` 中定义前后两框，再参考 `rewrite_e`，用 `ports` 定义输入输出、`gate` 放置节点、`wire` 连接端口。连线坐标按信号流向排列，末点是箭头尖端。
- **保持信号对应**：让同一信号在两幅子图中沿用字母与端口次序。跨线处用 `bridge` 表示跨越，条件支路用 `tf` 标明 T/F。
- **调整版面与说明**：在 `PALETTE`、`FONTS` 和 `LAYOUT` 中统一颜色、字号及线宽。在 `NOTES` 更新规则名、适用等式和局部作用，在 `FOOTNOTE` 更新多条规则共同支持的结论。

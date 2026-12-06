# 分设计中位数与合并累积分布 · Per-design medians and pooled CDFs

**Paper source** — *Cocotb-PYNQ-PR: From Co-Simulation to Deployment — A Unified DFX Framework for PYNQ*, FPL 2026, Fig. 5, p. 7.

**Caption** — “Fig. 5. Per-swap latency: process (•) vs. library (■) swap. (a) per-design medians; the ≈18× gap holds on all four. (b) pooled CDFs over 6,000 swaps; medians 5.70 ms (process) and 0.31 ms (library).”

**Replica fidelity** — 1081 × 858 px · ink IoU **0.8996** · MAE **1.16** on the 0–255 channel scale.

## 适用原文场景 · When to use

当论文声称一种机制在多个工作负载上都能降低延迟，并且有重复测量数据时，可将两种证据并排呈现。左图逐项检查收益是否一致，右图展示合并样本中各分位数的延迟差距。本例在相同的 100 µs 轮询间隔下比较进程重启与库重载，统一了影响延迟的测量条件。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文证据 | 视觉编码 | Python 实现 |
|---|---|---|
| 进程路径重新启动 RM，库路径保留宿主进程并重新绑定符号 | 红圆表示 process，青方块表示 library。图例、逐设计点和 CDF 中位点共用这套编码 | `PALETTE`、`symbol()` |
| axi、stream、switch、dual dma 的中位延迟均相差约 18 倍 | 每个设计包含两个横向错开的点。对数纵轴上近乎相等的垂直间距表示近乎相等的倍率 | `DESIGNS`、`design_panel()` |
| 四个设计共测量 6,000 次交换，两种机制的延迟分布分离 | 右图按机制各绘一条合并 CDF。相同累计概率处，曲线越靠左，延迟越低 | `CDF_PATHS`、`cdf_panel()` |
| 合并中位数从 5.70 ms 降至 0.31 ms | 在 CDF = 0.5 处设置带形状的标记，并用同色文字标出毫秒值 | `MEDIANS`、`symbol()` |

## 可迁移改造点 · Adaptation guide

- 用新设计名称和两种方法的中位数替换 `DESIGNS`，并调整类别标签坐标。通过 `LAYOUT` 设置类别间距、面板宽度和对数轴比例。
- 本复刻的逐设计点值与 CDF 路径由参考图估计。迁移到新实验时，将各方法的延迟样本由小到大排序，用延迟和累计占比生成新的 `CDF_PATHS`，从同一批样本计算 `MEDIANS`，并更新面板标题中的倍率。
- 用 `PALETTE` 和 `FONTS` 更换配色与字体。顶部的 `preceding-page-text` 分组保留了原始页面裁切片段，单独排版图表时可删除该组。

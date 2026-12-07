# 带宽与容量的权衡 / Throughput curves with a specification table

**来源 / Source** — *Oaken: Fast and Efficient LLM Serving with Online-Offline Hybrid KV Cache Quantization*, ISCA 2025, Figure 4, p. 4.

> Figure 4: Throughput of accelerators equipped with HBM and LPDDR memory when using (a) Llama2-13B and (b) OPT-30B (OOM refers to “Out-of-Memory.”). (c) Accelerator specification with HBM and LPDDR memory.

**复现结果 / Fidelity** — 988 × 836 px，ink_iou = 0.9019，mae = 2.91。吞吐量取自图中数据点的位置，为近似值。

## 适用原文场景 / When to Use

适合解释同一硬件选择为何会随工作负载而改变性能表现。原文将输入和输出序列长度均固定为 1K，以两种模型分别测试批大小的影响。Llama2-13B 可以利用 HBM 的高带宽。OPT-30B 的大批量推理则受显存容量限制，此时读者既需要看每秒处理多少 token，也需要看哪种配置还能运行。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念 | 读者看到的证据 | Python 中的编码 |
|---|---|---|
| 随批大小增加，Llama2-13B 的 HBM 吞吐量始终较高 | 左图深青色菱形曲线位于浅青色圆点曲线上方 | `PANELS` 的 `llama` 数据、`PALETTE` 与 `marker()` |
| 比较相同批大小下的两种模型 | 两图横轴类别等距且顺序相同。纵轴上限分别为 1000 和 300 token/sec | `BATCHES`、`PANELS` 中的 `limit` 与 `step` |
| OPT-30B 受 HBM 容量限制 | HBM 最后一个有效点位于 batch 8，旁标 OOM。LPDDR 延伸到 batch 32 | `opt` 的两个数据序列长度不同，`panel()` 在 HBM 末端标注 |
| 计算配置相同，内存配置不同 | 表中前四行相同，末两行并列给出 80/256 GB 容量与 2.0/1.1 TB/s 带宽 | `SPECS` 的逐行对照与 `table()` 的三条横线 |

## 可迁移改造点 / Adaptation Guide

- 更换模型或批大小时，在 `PANELS` 和 `BATCHES` 填入实测数据，使序列与类别一一对应。仅在确认内存不足时保留 OOM 标注。
- 改变坐标范围或类别数量时，同步更新 `tick_baselines`、`panel()` 中的刻度文字起点和 `GRID_LEVELS`。可移除相应面板的网格位置覆盖，让网格按新量程均分。
- 用 `SPECS` 替换硬件参数，在 `LAYOUT` 中调整表格行基线、列文字起点和横线。两张图共用 `SERIES`、`PALETTE` 和 `marker()`，从图例到数据点均保持一致。

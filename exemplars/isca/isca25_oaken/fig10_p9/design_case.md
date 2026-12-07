# 稠密与稀疏 KV 缓存的分页寻址 / Dense and sparse KV-cache addressing

**论文**　*Oaken: Fast and Efficient LLM Serving with Online-Offline Hybrid KV Cache Quantization*，ISCA 2025，图 10，第 9 页。

**原图注**　“Figure 10: Operations of memory management unit (MMU) for handling dense and sparse data.”

**复刻指标**　1039 × 530 px，ink_iou = 0.9745，mae = 3.73。

## 适用原文场景 / When to Use

当论文需要解释“给定一个 token，硬件如何找到其缓存数据，又如何知道要传多少”时，可用三栏图串起逻辑数据、地址表和物理页。Oaken 的例子尤其适合说明变长访存：同一层、同一注意力头的两个 token 均有 4 × 4 的稠密块，旁边的稀疏记录却分别占四行和两行。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 读图线索 | 绘图入口 |
|---|---|---|
| 按 token 管理量化 KV 缓存 | 左栏固定 Layer 1、Head 1，逐个 token 并列显示矩阵和 idx/g/s 记录 | `TOKENS`、`tokens()`、`records()` |
| 定长稠密传输 | 上表地址从 0x0000 开始，每次增加 0x04，Xfer Size 均为 0x04 | `REGISTERS` 的 Dense 条目 |
| 变长稀疏传输 | 下表传输量依次为 0x02、0x02、0x01、0x01，后一行起址随前一行长度变化 | `REGISTERS` 的 Sparse 条目 |
| MMU 根据表项定位页内数据 | 红框与折线跟踪同一 token 的两条访问路径，右栏保留对应的矩阵颜色和记录字段 | `routes()`、`PAGE_ROWS`、`pages()` |
| 序列长度与页边界 | 表侧的 Sequence Length 箭头和存储区侧的 Page 箭头分别标明两种范围，省略号表示后续条目 | `dimension()`、`dots()` |

## 可迁移改造点 / Adaptation Guide

- 替换数据示例时，同步修改 `TOKENS`、`REGISTERS` 和 `PAGE_ROWS`，让每个表项的地址与传输量对应到右侧页内的实际范围。
- 改变行数或页大小时，先调整 `LAYOUT` 中的行列边界，再更新 `registers()` 的文字基线、`pages()` 的分区及 `routes()` 的高亮范围。
- 更换论文配色或字体时，修改 `PALETTE` 和 `FONTS`。原标签的字距保存在 `TRACKING` 中，新标签默认使用字体自带字距。

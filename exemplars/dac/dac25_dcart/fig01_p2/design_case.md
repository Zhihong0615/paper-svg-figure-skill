# 并列检索路径与节点内存布局 · Search paths and node layouts

**论文来源 / Source**　*A Data-Centric Hardware Accelerator for Efficient Adaptive Radix Tree*，DAC 2025，Fig. 1，第 2 页。

**原图图注 / Caption**　“Fig. 1. The illustration of traditional radix tree and ART, where hexadecimal partial keys are shown to enhance clarity”

**复现指标 / Fidelity**　977 × 753 px，ink_iou = 0.9162，mae = 3.62。各 RGB 通道误差均不超过 15 的像素占 93.21%。

## 适用原文场景 / When to Use

当段落需要用同一组键解释两种索引的遍历差异，并将树高、共享前缀和节点容量联系起来时，可采用此构图。读者先在 (a)、(b) 沿箭头查找同一叶节点，再到 (c) 查看该路径中内部节点的键槽和指针怎样存放。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中如何读取 | 对应绘图代码 |
|---|---|---|
| 传统 radix tree 为 256 种字节值预留指针 | (a) 每层标出十六进制槽位。长空段与省略号压缩了稀疏数组的展示宽度。 | `traditional()`、`array()` |
| ART 的路径压缩 | 对照黑色 Key1 的终点，(a) 需再经过两层内部节点，(b) 从 node_B 的 02 槽直接到 KV。 | `adaptive()`、`arrow()`、`leaf()` |
| Key2 与 Key3 共用前缀 00 08 42 | (b) 中两次操作都经过 node_A、node_B、node_C，在 21 和 33 处分流。青、红叶标签与两个末端槽位对应。 | `adaptive-routes`、`LABELS`、`PALETTE` |
| 并发修改同一节点会产生锁竞争 | 青色锁紧贴 node_C，把同步开销定位到共享节点。 | `node-C-lock` 组 |
| 按实际分支数选择 N4、N16、N48 或 N256 | (c) 标明字段的数量和字节数。N4/N16 并列存放部分键与指针，N48 的虚线把字节槽映射到指针，N256 按字节值直接索引指针。 | `node_formats()`、`brace()`、`N48-slot-to-pointer` 组 |

## 可迁移改造点 / Adaptation Guide

- **替换示例键**时，在 `LABELS` 同步修改十进制值、十六进制值和沿途槽位。在 `traditional()`、`adaptive()` 中更新选中槽位及箭头端点，使两幅图指向相同的键。
- **替换节点格式**时，在 `node_formats()` 调整展示单元数、括线跨度及槽到指针的对应关系，并更新 `LABELS` 中的容量与字段字节数。
- **调整版式**时，用 `LAYOUT` 设置画布、单元格尺寸和线宽，用 `FONTS` 与 `PALETTE` 设置字体及路径颜色。各面板使用像素坐标，移动整幅子图可直接平移其 SVG 分组。

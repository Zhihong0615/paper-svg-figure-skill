# 共享输入的双面板注意力掩码对照 · Paired attention masks

**论文来源**　*Bat: Efficient Generative Recommender Serving with Bipartite Attention*，ASPLOS 2026，Figure 1。

**图注 / Caption**

> Figure 1. The Mechanism of GR Inference with Bipartite Attention. It can select either User-as-prefix attention or Item-as-prefix attention. We omit the other components in 𝐿 transformer blocks for simplicity. The hidden state of the last token is projected onto a logit space to estimate the user’s preference for candidate items. The attention across different items is masked out [84].

**复刻验证**　1627 × 921 px，ink_iou = 0.9191，mae = 2.77。

## 适用原文场景 / When to Use

当论文主张“同一请求中的两类实体可以交换顺序，而前缀的选择会改变缓存复用范围”时，可用此图解释机制。Bat 的例子中，用户前缀可供同一用户的多轮请求复用，商品前缀则让不同用户的请求共享热门商品的 KV 缓存。读者从底部的一条请求出发，沿箭头比较序列，再对照矩阵查看允许的依赖关系。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| 排序请求包含用户画像、候选商品、任务指令 | 三个虚线框分别给出实例。文字颜色与两组序列中的蓝、绿、粉色块对应 | `prompts`、`PALETTE` |
| 用户和商品交换前缀位置 | 实线箭头连接左侧序列，点划线箭头连接右侧序列。粉色指令始终位于末尾 | `connectors`、`token_strip` |
| 前缀可复用，其余部分须重算 | 彩色斜线标出缓存 token，括号标注 KV Cache 或 Recompute。矩阵中已缓存的部分以灰色斜线三角形表示 | `definitions`、`brace`、`matrix` |
| 每件商品独立，禁止跨商品注意力 | 商品沿对角线分块，虚线标示边界，跨商品区域留白。右图各商品的缓存三角形彼此分离 | `matrix` 中的 `steps` 与 `grid` |
| 相同注意力机制用于 L 层 Transformer | 每个矩阵右侧标一次 “x L” | `matrix` |

## 可迁移改造点 / Adaptation Guide

- **替换样例请求**　编辑 `PROFILE_LINES`、`ITEM_LINES` 和 `INSTRUCTION_LINES`。画像段落按词对齐，更换文字时同步调整每词的起始横坐标。候选列表换行后，在 `prompts` 中更新编号所在行。
- **改变序列或掩码**　在 `token_strip` 中修改水平 `segments` 和反向排列的垂直 `cells`。按新分界调整 `matrix` 的三角形、留白区和虚线，再移动 `brace` 的跨度及 `connectors` 的箭头落点。
- **调整版面**　用 `LAYOUT` 控制画布、矩阵高度、序列条和底部输入框，用 `PALETTE`、`FONTS` 统一颜色与字号。SVG 内各面板、序列条和输入框均有独立命名分组。

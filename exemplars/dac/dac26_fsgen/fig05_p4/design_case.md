# 参数化网络拓扑图谱 · Network topology atlas

**论文来源**　*FSGen: Agile Fused and Sparse Accelerator Generator with Accurate Power Model for LLM Applications*，DAC 2026，图 5。

**原图图注**　“Figure 5: Design space of networks with a 2×2 PE Array. The space is derived from sparse mappings Φ and sparsity tilings.”

**复刻验证**　1847 × 1004 px，ink IoU **0.9503**，MAE **3.57**（RGB 通道取值 0–255）。

## 适用原文场景 · When to Use

当论文从离散参数推导多种硬件连接方式，并需要读者判断“改变哪个参数，会让数据走哪条路”时，可采用这类小多图。FSGen 从稀疏映射 Φ 和稀疏分块出发，经筛选得到 14 种网络。每格保留相同的四个 PE 地址，读者可以沿黄色箭头比较同一目的地在不同配置下如何接收数据。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 视觉编码 | 对应绘图结构 |
|---|---|---|
| 2×2 PE array | 浅蓝圆角框内分两行写 PE 和行列地址，各格重复该阵列 | `Panel.pe` |
| Copy c，每个输入端口的扇入 | 绿色块标出输入来源，黄色路径展示进入交换网络的连接，上方条件注明 c | `port`、`arrow`、`elbow` |
| Group g，交叉开关的数量 | 白色框内的 × 或 X 表示开关，通过并列或分组放置呈现网络组成 | `crossbar` |
| 输入 i、输出 o 的端口关系 | 斜体条件标明 i=o 或 i>o，开关两侧画出对应路径 | `label`、`route` |
| Multicast m，每个输出端口的扇出 | 比较 (1a) 与 (2a)，独立路径变为共享一段干线、分别指向两个 PE 的箭头 | `draw_panel_1a`、`draw_panel_2a` |
| Systolic s，由复用分析确定的逐级传输 | 第三行加入级间箭头；在 (3a) 中，左侧 PE 将数据转发给相邻 PE | `draw_panel_3a`、`arrow` |
| 14 个候选网络的分类 | 两条虚线分出单播、多播、脉动三行。每格上列参数、下列拓扑名，首行右侧解释参数 | `LAYOUT["row_rules"]`、`PANELS`、`draw_legend` |

## 可迁移改造点 · Adaptation Guide

- **更换阵列**　从最接近的 `draw_panel_*` 函数开始，增减 `pe` 调用并更新地址，再按实际数据流配置端口和箭头。`elbow` 使用沿箭头方向的局部坐标。
- **更换分类**　为每个有效参数组合定义一个面板，修改斜体条件和粗体名称，将函数加入 `PANELS`。同步调整面板坐标、`LAYOUT` 中的画布与分隔线，以及 `draw_legend`。
- **更换版式**　用 `PALETTE` 修改语义色，用 `FONTS` 和 `STYLES` 调整字体、字号与字重。`ADVANCES` 和 `KERNING` 控制标题字距，可随目标字体重新标定。

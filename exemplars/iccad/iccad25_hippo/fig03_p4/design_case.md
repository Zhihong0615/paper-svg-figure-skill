# 代码到访存图的双栏对照 · HLS memory-access patterns

**来源**　*HIPPO: A Hierarchy-Preserving and Noise-Tolerant Pre-HLS Power Modeling Framework for FPGA*，ICCAD 2025，第 4 页，图 3。  
**原图图注**　“Fig. 3: Memory accesses patterns: unicast and multicast.”  
**复刻验证**　1081 × 591 px，ink_iou = 0.892，mae = 2.72。

## 适用原文场景 · When to use

当段落说明如何在控制数据流图（CDFG）中连接数组元素与访存操作，并将连接模式分为单播、组播时，可采用这种上下对应的双栏图。上半部保留影响并行访问的 HLS 指令和索引表达式，下半部让读者沿箭头核对每个端口能向哪些 load 节点供数。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 论文语义或图中实例 | 视觉编码 | Python 入口 |
|---|---|---|
| 两个例子都对数组 x 做因子为 4 的循环分区 | 两个虚线代码框内重复蓝色分区指令，中央绿色处理框与灰色曲箭头连接代码层和图层 | `code_panel()`、`process()` |
| 展开方式与读地址共同决定访存模式 | 红色突出展开因子及读取下标 i。右侧内层循环变量为 j，两个展开的读取仍使用 i | `pragma()`、`loop()` 和 `code_panel()` 中的读取表达式 |
| 从数组元素到相应访存操作添加有向边 | 蓝色端口在上，粉红色 load 在下。黑色箭头指向接收数据的操作 | `network()`、`arrow()` |
| 单播与组播 | 左边每个端口只连一个 load，目标标为 x[n]、x[n+1]。右边每个端口分出两条边，两个目标都标为 x[n] | `NETWORKS` 的端点序号对、`network()` 的地址标签 |
| 图中下标代表一系列访问 | 靠近端口层的虚线框给出 m 的步长 4，靠近 load 层的两个框给出各自的 n 序列 | `build()` 中的 `index-sequences` 组 |

## 可迁移改造点 · Adaptation guide

- **先改拓扑。** 在 `NETWORKS` 中设定端口与 load 的横坐标，以及从端口到 load 的零基序号对。同步修改 `network()` 中的地址表达式和 `build()` 中的下标序列。
- **再改代码例子。** 在 `code_panel()` 中替换分区、展开因子、循环和读取下标，检查每条边与新的读取地址一致。
- **最后调版式。** `LAYOUT` 控制画布、代码框、节点高度及尺寸，`PALETTE` 和 `FONTS` 控制颜色与字体。`TYPE_PROFILES` 保存原图文字的字距与基线，新标签可直接使用默认排版。

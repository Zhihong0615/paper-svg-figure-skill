# 共享距离计算与质心更新回路 · Cluster merge datapath

**论文**　*ImageHD: Energy-Efficient On-Device Continual Learning of Visual Representations via Hyperdimensional Computing*，FCCM 2026。  
**图注**　“Fig. 4. Cluster Merge Unit (CMU)”  
**复刻结果**　1082 × 492 px，ink IoU **0.9499**，MAE **4.00**。

## 适用原文场景 · When to Use

当段落需要解释“两个算法阶段如何共用一组硬件”时，可采用这个图式。读者可从左侧类别超向量（HV）追踪一次距离计算，再查看右侧初始化与迭代更新各自怎样使用距离结果。若段落强调迭代，沿紫色回写线即可找到下一轮使用的质心。所给论文上下文仅收录图注，以下机制依据图内标注解读。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 图中概念 | 视觉编码与阅读方式 | 对应绘图结构 |
|---|---|---|
| Current Class HVs 与 Centroid HVs | 左侧矩阵呈现类别 HV，顶部横排呈现质心。虚线框标出送入阵列的局部范围。 | `inputs()`、`grid()` |
| 距离计算与最小值比较 | 含叉圆表示逐位 XOR，含加号圆表示累加。读者沿蓝色箭头依次找到局部距离缓冲、比较器和全局缓冲。 | `distance_engine()`、`operator()`、`min_comparator()` |
| kMeans++ Initialization | 橙框内的 FIFO 传递距离与索引。两列标有 top-M 的寄存器表示插入与移位，红线标出随机选取初始质心的路径。 | `initialization()`、`fifo()` |
| Lloyd Iteration | 下方 FIFO 增加质心字段。累加阵列和计数列参与更新，紫色路径把二值化后的质心写回顶部。 | `lloyd()`、`wire()` |
| 运算顺序与硬件位置 | 图中彩色编号与说明区的同号圆点配对，可由算法步骤定位到存储器、计算单元或反馈线。 | `STEPS`、`annotations()` |

## 可迁移改造点 · Adaptation Guide

- **调整数据规模**　修改 `LAYOUT["classes"]`、`ROWS` 和 `grid()` 的列数。增加列时，同步调整显式列偏移、虚线窗口和取数箭头。
- **替换阶段**　在 `initialization()` 或 `lloyd()` 中替换寄存器和算子，用 `wire()` 指定新的折点及端口位置。通过 `LAYOUT` 调整模块边框，再用 `captions()` 更新标签。
- **更新解说**　在 `STEPS` 中成对设置模块编号与说明编号的位置，并更新 `annotations()` 的步骤文字。`PALETTE` 和 `FONTS` 控制配色与字体。

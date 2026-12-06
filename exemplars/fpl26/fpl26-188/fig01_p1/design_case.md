# 从感受野到事件影响域 / Receptive field and event influence

**图型**　并排的卷积数据流示意图，下接共享的计算量分析框。  
**论文**　*ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression*，FPL26，Fig. 1。  
**原图图注**　“The computation model of different convolutions.”  
**复刻验证**　1073 × 643 px，ink_iou = 0.9602，mae = 1.05。

## 适用原文场景 / When to use

当段落比较两种算法由谁触发、更新哪些位置，以及稀疏性如何改变运算量时，可采用此图型。ExSpike 左图从一个输出神经元回看其输入感受野，右图从一个输入脉冲查看其输出影响域。读者沿相反方向阅读相同尺寸的网格，即可把局部更新与下方的 MAC 计数联系起来。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| TConv 对感受野内所有输入通道做加权累加 | 红框圈出 3 × 3 输入窗口，虚线将窗口与单个绿色输出单元相连 | `MAPS`、`connections()` |
| EConv 中每个输入脉冲具有固定的空间影响范围 | 紫色输入格中的红色波形表示事件，虚线展开到绿色输出窗口 | `SPIKES`、`pulse()`、`connections()` |
| 输入与输出均有通道维度，事件作用于各输出通道 | 错位双层网格表示通道堆叠，边缘标注 H、W、C；括线 k 标记局部窗口的宽度 | `stack()`、`dimensions()`、`typeset()` |
| 跳过零输入，仅处理活动事件 | 弯箭头连接两个脉冲格，红色虚线箭头把 “Zeros skipped” 指向跳过的区间 | `connections()`、`TEXT_RUNS` |
| TConv 成本由层尺寸决定，EConv 成本随活动事件数变化 | 同一框内列出两式，下括线将 α · Cᵢ · Hᵢ · Wᵢ 标为事件数，末行给出 MAC 比值 | `LAYOUT["cost_box"]`、`dimensions()`、`TEXT_RUNS` |

## 可迁移改造点 / Adaptation guide

- **更换事件样例**　修改 `MAPS` 中以零为起点的行列索引，并同步移动 `SPIKES` 中的波形原点。用 `PALETTE` 统一修改事件、活动格和输出区的颜色。
- **更换窗口或层尺寸**　调整 `LAYOUT` 的单元格尺寸与行偏移、`grid()` 的列数，以及 `MAPS` 的前后层原点。同步更新 `connections()` 的窗口和虚线端点，以及 `dimensions()` 的括线跨度。
- **替换计算模型**　在 `TEXT_RUNS` 中修改公式、上下标、定义和分图标题。新的普通标签可将字母横坐标列表留空，并使用单一基线，让字体自然排版。公式变化时同步移动事件数括线并调整计算框。

# 双指标约束的迭代剪枝 · Hardware-guided structured pruning

**论文**　*ARMOR: Robust and Efficient CNN-Based SAR ATR through Model-Hardware Co-Design*，FPL 2026，图 2。  
**原图题注**　“Fig. 2. Overview of hardware-guided structured pruning.”  
**复刻指标**　1682 × 933 px，ink_iou = 0.9016，MAE = 3.72。

## 适用原文场景 · When to use

当一段方法描述同时回答“下一步剪什么”“何时保存模型”“何时停止”时，可用此图式。ARMOR 在每轮剪枝前结合通道显著性与预期硬件收益选择通道，在剪枝后重新评估鲁棒性与硬件成本。将保存候选模型与终止循环分成两条支路，读者便能分辨两种判定的作用。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | 对应绘图元素 |
|---|---|---|
| 对抗训练得到的初始鲁棒模型 | 虚线初始化箭头进入淡黄色模型框，后续轮次从下方回到同一框 | `initialize`、`pruned-model`、`feedback` |
| 显著性与预期硬件收益共同决定剪枝对象 | 两个白色分析框的输出合流，再进入通道剪枝框 | `saliency`、`gain`、`analysis-merge`、`pruning` |
| 解析硬件模型既预测收益，也支持剪枝后评估 | 淡紫色矩形分别向上和向右输出 | `hardware`、`gain-input`、`estimate-hardware` |
| 鲁棒性下降超过容忍度时停止 | 评估框右下方的蓝色判定框向下连接 Terminate | `estimator`、`stop`、`terminate` |
| 鲁棒性仍可接受且硬件目标取得足够进展时保存检查点 | 左侧蓝色保存判定框指向黄色候选集合，虚线箭头交给用户选择部署方案 | `save`、`candidates`、`user-selection` |
| 继续迭代以收集不同折中点 | 长折线从评估框返回当前模型，圈号 ⑦ 标明回路 | `feedback`、`STEPS` |

## 可迁移改造点 · Adaptation guide

- 在 `NODES` 中替换模型、分析量和判定条件，设置各框的位置、尺寸、文字基线和行宽。若预测器同时服务两个阶段，可沿用紫色框的双出口。
- 在 `ROUTES` 中设置起点、折点、终点和箭头方向。调整保存、停止或回流的位置后，同步移动 `STEPS` 中的圈号。
- `PARAGRAPH` 保存截图上方的原文、基线和每词起点。单独使用流程图时可移除 `paper-excerpt` 分组，并调整画布视窗。`PALETTE`、`FONTS` 和 `LAYOUT` 控制颜色、字体和画布尺寸。已有标签使用 `LABEL_ORIGINS` 微调字距，新标签按给定行宽自动排版。
